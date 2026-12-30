"""Read-only structural reader for ``PAniDataFile`` (``.pat``) files.

The tag-walking strategy mirrors UNI2-IM's ``PatReader.cpp`` (commit
0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b, GPL-3.0) so that counts, offsets
and extracted DDS payloads stay comparable with the integration target. This
is an independent MIT-licensed implementation.

This module is deliberately read-only. It does not rebuild ``.pat`` files,
re-encode RLE streams, or claim that extracted sprites can be reconstructed
into the game at runtime.
"""

from __future__ import annotations

import hashlib
import os
import re
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .errors import PatError, PatExtractionError
from .issues import Issue

SIGNATURE = b"PAniDataFile"
BODY_OFFSET = 0x20
MAX_SURFACE_BYTES = 64 * 1024 * 1024
MAX_PAT_BYTES = 512 * 1024 * 1024

TOP_TAGS = (b"P_ST", b"PPST", b"PGST", b"VEST", b"_END")
CUT_TAGS = (
    b"PPNA",
    b"PPNM",
    b"PPUV",
    b"PPCC",
    b"PPSS",
    b"PPPA",
    b"PPTP",
    b"PPPP",
    b"PPTE",
    b"PPJP",
    b"PPED",
)
ATLAS_TAGS = (b"PGST", b"PPST", b"P_ST", b"VEST", b"_END")

# Payload byte counts after the 4-byte tag, as handled by PatReader.cpp.
SPRITE_TAG_PAYLOADS: dict[bytes, int] = {
    b"PRXY": 8,
    b"PRZM": 8,
    b"PRAS": 8,
    b"PRST": 4,
    b"PRID": 4,
    b"PRPR": 4,
    b"PRCL": 4,
    b"PRSP": 4,
    b"PRFL": 1,
    b"PRAL": 1,
    b"PRRV": 1,
    b"PRA3": 16,
    b"PRED": 0,
    b"APRC": 0,
    b"LPRA": 0,
}

_SAFE_FILENAME = re.compile(r"[^A-Za-z0-9._-]+")


def _tag(data: bytes, at: int, name: bytes) -> bool:
    return at + 4 <= len(data) and data[at : at + 4] == name


def _i32(data: bytes, at: int) -> int:
    return struct.unpack_from("<i", data, at)[0] if at + 4 <= len(data) else 0


def _u32(data: bytes, at: int) -> int:
    return struct.unpack_from("<I", data, at)[0] if at + 4 <= len(data) else 0


def _f32(data: bytes, at: int) -> float:
    return struct.unpack_from("<f", data, at)[0] if at + 4 <= len(data) else 0.0


def _resync(data: bytes, at: int, tags: tuple[bytes, ...]) -> int:
    """Find the next tag at or after ``at + 4`` (same offset rule as UNI2-IM)."""

    probe = at + 4
    size = len(data)
    while probe + 4 <= size:
        for name in tags:
            if data[probe : probe + 4] == name:
                return probe
        probe += 1
    return size


def _decode_cp932(raw: bytes) -> str:
    return raw.split(b"\0", 1)[0].decode("cp932", errors="replace")


def _decode_atlas_name(raw: bytes) -> str:
    return raw.split(b"\0", 1)[0].decode("ascii", errors="replace")


@dataclass
class Sprite:
    id: int = 0
    part: int = -1
    x: int = 0
    y: int = 0
    zoom_x: float = 1.0
    zoom_y: float = 1.0
    tint: int = 0xFFFFFFFF
    priority: int = 0
    blend: int = 0
    pitch: float = 0.0
    yaw: float = 0.0
    turns: float = 0.0
    pras: tuple[int, int] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "part": self.part,
            "x": self.x,
            "y": self.y,
            "zoom_x": self.zoom_x,
            "zoom_y": self.zoom_y,
            "tint": self.tint,
            "priority": self.priority,
            "blend": self.blend,
            "pitch": self.pitch,
            "yaw": self.yaw,
            "turns": self.turns,
            "pras": list(self.pras) if self.pras is not None else None,
        }


@dataclass
class Pattern:
    name: str
    offset: int
    name_bytes: int
    has_pana: bool = True
    sprites: list[Sprite] = field(default_factory=list)

    def summary_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "offset": self.offset,
            "name_bytes": self.name_bytes,
            "has_pana": self.has_pana,
            "sprite_count": len(self.sprites),
        }


@dataclass
class Part:
    id: int
    offset: int
    name: str = ""
    atlas: int = 0
    u: int = 0
    v: int = 0
    w: int = 0
    h: int = 0
    pivot_x: int = 0
    pivot_y: int = 0
    width: int = 0
    height: int = 0
    ref_width: int = 0
    ref_height: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "offset": self.offset,
            "name": self.name,
            "atlas": self.atlas,
            "uv": [self.u, self.v, self.w, self.h],
            "pivot": [self.pivot_x, self.pivot_y],
            "size": [self.width, self.height],
            "reference_size": (
                [self.ref_width, self.ref_height]
                if self.ref_width or self.ref_height
                else None
            ),
        }


@dataclass
class Atlas:
    id: int
    offset: int
    name: str = ""
    width: int = 0
    height: int = 0
    format_bytes: bytes = b""
    format_label: str = ""
    packed_size: int = 0
    surface_bytes: int = 0
    plain_bytes: int = 0
    stream_bytes: int = 0
    storage: str = "none"
    data_offset: int = 0
    dds: bytes | None = None
    dds_header_ok: bool = False
    rle_complete: bool | None = None
    rle_written: int | None = None
    rle_consumed: int | None = None
    ref_width: int = 0
    ref_height: int = 0

    @property
    def dds_sha256(self) -> str | None:
        if self.dds is None:
            return None
        return hashlib.sha256(self.dds).hexdigest()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "offset": self.offset,
            "name": self.name,
            "width": self.width,
            "height": self.height,
            "format": self.format_label,
            "packed_size": self.packed_size,
            "surface_bytes": self.surface_bytes,
            "plain_bytes": self.plain_bytes,
            "stream_bytes": self.stream_bytes,
            "storage": self.storage,
            "data_offset": self.data_offset,
            "dds_bytes": len(self.dds) if self.dds is not None else 0,
            "dds_sha256": self.dds_sha256,
            "dds_header_ok": self.dds_header_ok,
            "rle_complete": self.rle_complete,
            "rle_written": self.rle_written,
            "rle_consumed": self.rle_consumed,
            "reference_size": (
                [self.ref_width, self.ref_height]
                if self.ref_width or self.ref_height
                else None
            ),
        }


@dataclass
class PatDocument:
    source: str
    file_size: int
    sha256: str
    signature_ok: bool
    saw_end: bool
    trailing_bytes: int
    patterns: list[Pattern]
    parts: dict[int, Part]
    atlases: list[Atlas]
    issues: list[Issue]
    path: Path | None = None

    @property
    def ok(self) -> bool:
        return not any(issue.is_error for issue in self.issues)

    @property
    def sprite_count(self) -> int:
        return sum(len(pattern.sprites) for pattern in self.patterns)

    @property
    def atlases_with_dds(self) -> int:
        return sum(1 for atlas in self.atlases if atlas.dds)

    def summary_dict(self, *, include_details: bool = True) -> dict[str, Any]:
        data: dict[str, Any] = {
            "source": self.source,
            "file_size": self.file_size,
            "sha256": self.sha256,
            "signature_ok": self.signature_ok,
            "saw_end_marker": self.saw_end,
            "trailing_bytes": self.trailing_bytes,
            "counts": {
                "patterns": len(self.patterns),
                "sprites": self.sprite_count,
                "parts": len(self.parts),
                "atlases": len(self.atlases),
                "atlases_with_dds": self.atlases_with_dds,
                "patterns_without_pana": sum(
                    1 for pattern in self.patterns if not pattern.has_pana
                ),
            },
            "atlases": [atlas.to_dict() for atlas in self.atlases],
            "issues": [issue.to_dict() for issue in self.issues],
            "ok": self.ok,
        }
        if include_details:
            data["parts"] = [part.to_dict() for part in self.parts.values()]
            data["patterns"] = [pattern.summary_dict() for pattern in self.patterns]
        return data


# ------------------------------------------------------------------ primitives
def expected_surface_size(format_bytes: bytes, width: int, height: int) -> int:
    """Return the DDS surface byte count understood by PatReader, or 0."""

    if width <= 0 or height <= 0 or len(format_bytes) != 4:
        return 0
    if format_bytes == b"DXT5":
        return ((width + 3) // 4) * ((height + 3) // 4) * 16
    if format_bytes == b"DXT1":
        return ((width + 3) // 4) * ((height + 3) // 4) * 8
    value = struct.unpack("<I", format_bytes)[0]
    pixels = width * height
    if value in (21, 22):
        return pixels * 4
    if value in (23, 25, 26):
        return pixels * 2
    return 0


def _format_label(format_bytes: bytes) -> str:
    if format_bytes == b"DXT5":
        return "DXT5"
    if format_bytes == b"DXT1":
        return "DXT1"
    if len(format_bytes) == 4:
        value = struct.unpack("<I", format_bytes)[0]
        if value in (21, 22, 23, 25, 26):
            return str(value)
        return f"0x{format_bytes.hex()}"
    return "unknown"


@dataclass(frozen=True)
class RleInfo:
    packed: int
    plain: int
    consumed: int
    written: int
    complete: bool
    stream_consumed: bool
    within_stream: bool


def rle_decode(data: bytes, offset: int, packed: int, plain_size: int) -> tuple[bytes, RleInfo]:
    """Decode a PAT atlas RLE stream.

    A non-zero byte is a literal byte. A zero byte is followed by a value and
    a repeat count (``[0x00, value, count]``). Output is zero-filled to
    ``plain_size`` exactly like PatReader's ``RleDecode``.
    """

    if plain_size < 0 or plain_size > MAX_SURFACE_BYTES:
        raise PatError(
            f"RLE plain size {plain_size} is outside 0..{MAX_SURFACE_BYTES}"
        )
    out = bytearray(plain_size)
    start = max(offset, 0)
    end = start + max(packed, 0)
    size = len(data)
    read = start
    write = 0

    while read < end and read < size and write < plain_size:
        byte = data[read]
        if byte != 0:
            out[write] = byte
            write += 1
            read += 1
            continue
        if read + 2 >= end or read + 2 >= size:
            break
        value = data[read + 1]
        count = data[read + 2]
        if count > plain_size - write:
            count = plain_size - write
        if count:
            out[write : write + count] = bytes([value]) * count
        write += count
        read += 3

    info = RleInfo(
        packed=max(packed, 0),
        plain=plain_size,
        consumed=read - start,
        written=write,
        complete=write == plain_size,
        stream_consumed=read == end,
        within_stream=offset >= 0 and offset + max(packed, 0) <= size,
    )
    return bytes(out), info


# -------------------------------------------------------------------- parsing
def _read_pattern(data: bytes, doc: PatDocument, at: int) -> int:
    has_pana = _tag(data, at, b"PANA")
    offset = at
    length = 0
    raw_name = b""

    if has_pana:
        if at + 5 > len(data):
            doc.issues.append(
                Issue("error", "pattern_header_truncated", f"PANA at {at:#x} is truncated")
            )
            return len(data)

        length = data[at + 4]
        raw_name = data[at + 5 : at + 5 + length]
        if at + 5 + length > len(data):
            doc.issues.append(
                Issue(
                    "error",
                    "pattern_name_truncated",
                    f"pattern name at {at:#x} extends beyond the file",
                )
            )
        at += 5 + length
    # Three installed files contain unnamed P_ST patterns without a PANA
    # block. UNI2-IM's PatReader stops the whole walk there; this reader
    # continues structurally with an empty name, matching the optional-PANA
    # walk described in the evidence log.

    pattern = Pattern(
        name=_decode_cp932(raw_name),
        offset=offset,
        name_bytes=length,
        has_pana=has_pana,
    )
    doc.patterns.append(pattern)

    current: Sprite | None = None
    while at + 4 <= len(data):
        if _tag(data, at, b"P_ED"):
            return at + 4

        tag = data[at : at + 4]
        payload = SPRITE_TAG_PAYLOADS.get(tag)
        if payload is None:
            at += 1
            continue

        if tag == b"PRST":
            current = Sprite(id=_i32(data, at + 4))
            pattern.sprites.append(current)
            at += 4 + payload
            continue

        if current is not None:
            if tag == b"PRID":
                current.part = _i32(data, at + 4)
            elif tag == b"PRXY":
                current.x = _i32(data, at + 4)
                current.y = _i32(data, at + 8)
            elif tag == b"PRZM":
                current.zoom_x = _f32(data, at + 4)
                current.zoom_y = _f32(data, at + 8)
            elif tag == b"PRCL":
                current.tint = _u32(data, at + 4)
            elif tag == b"PRPR":
                current.priority = _i32(data, at + 4)
            elif tag == b"PRAL":
                current.blend = data[at + 4] if at + 4 < len(data) else 0
            elif tag == b"PRA3":
                current.pitch = _f32(data, at + 8)
                current.yaw = _f32(data, at + 12)
                current.turns = _f32(data, at + 16)
            elif tag == b"PRAS":
                current.pras = (_i32(data, at + 4), _i32(data, at + 8))

        at += 4 + payload

    return len(data)


def _read_part(data: bytes, doc: PatDocument, at: int, part_id: int) -> int:
    part = Part(id=part_id, offset=at)

    while at + 4 <= len(data):
        if _tag(data, at, b"PPED"):
            at += 4
            break

        if _tag(data, at, b"PPNA"):
            if at + 4 >= len(data):
                doc.issues.append(
                    Issue(
                        "error",
                        "part_name_truncated",
                        f"part {part_id} PPNA at {at:#x} is truncated",
                    )
                )
                at = len(data)
                break
            length = data[at + 4]
            raw = data[at + 5 : at + 5 + length]
            if at + 5 + length > len(data):
                doc.issues.append(
                    Issue(
                        "error",
                        "part_name_truncated",
                        f"part {part_id} name at {at:#x} extends beyond the file",
                    )
                )
            part.name = _decode_cp932(raw)
            at += 5 + length
            continue

        if _tag(data, at, b"PPNM"):
            at += 4 + 0x20
            continue

        if _tag(data, at, b"PPUV"):
            part.u = _i32(data, at + 4)
            part.v = _i32(data, at + 8)
            part.w = _i32(data, at + 12)
            part.h = _i32(data, at + 16)
            at += 20
            continue

        if _tag(data, at, b"PPCC"):
            part.pivot_x = _i32(data, at + 4)
            part.pivot_y = _i32(data, at + 8)
            at += 12
            continue

        if _tag(data, at, b"PPSS"):
            part.width = _i32(data, at + 4)
            part.height = _i32(data, at + 8)
            at += 12
            continue

        if _tag(data, at, b"PPTP"):
            part.atlas = _i32(data, at + 4)
            at += 8
            continue

        if _tag(data, at, b"PPTE"):
            if at + 8 <= len(data):
                part.ref_width, part.ref_height = struct.unpack_from("<HH", data, at + 4)
            at += 8
            continue

        if _tag(data, at, b"PPPA") or _tag(data, at, b"PPPP"):
            at += 8
            continue

        if _tag(data, at, b"PPJP"):
            at += 12
            continue

        at = _resync(data, at, CUT_TAGS)

    if part_id in doc.parts:
        doc.issues.append(
            Issue(
                "warning",
                "duplicate_part_id",
                f"part id {part_id} appears more than once; the later record wins (as in UNI2-IM)",
            )
        )
    doc.parts[part_id] = part
    return at


def _check_dds(atlas: Atlas, doc: PatDocument) -> None:
    dds = atlas.dds
    if not dds:
        return
    if len(dds) < 128 or dds[:4] != b"DDS " or _u32(dds, 4) != 124:
        atlas.dds_header_ok = False
        doc.issues.append(
            Issue(
                "error",
                "atlas_dds_header_invalid",
                f"atlas {atlas.id} ({atlas.name or 'unnamed'}) does not start with a "
                "128-byte DDS header",
            )
        )
        return
    atlas.dds_header_ok = True
    height, width = struct.unpack_from("<II", dds, 12)
    if width and height and (width, height) != (atlas.width, atlas.height):
        doc.issues.append(
            Issue(
                "warning",
                "atlas_dds_dimension_mismatch",
                f"atlas {atlas.id} header says {atlas.width}x{atlas.height} but its DDS "
                f"header says {width}x{height}",
            )
        )
    expected = 128 + atlas.surface_bytes
    if atlas.surface_bytes and len(dds) != expected:
        doc.issues.append(
            Issue(
                "warning",
                "atlas_dds_size_mismatch",
                f"atlas {atlas.id} DDS is {len(dds)} bytes; expected {expected} for "
                f"{atlas.width}x{atlas.height} ({atlas.format_label})",
            )
        )


def _read_atlas(data: bytes, doc: PatDocument, at: int, atlas_id: int) -> int:
    atlas = Atlas(id=atlas_id, offset=at)
    stream_at = 0
    stream_len = 0
    dds: bytes | None = None
    size = len(data)

    while at + 4 <= size and not _tag(data, at, b"PGED"):
        if _tag(data, at, b"PGNM"):
            raw = data[at + 4 : at + 4 + 0x20]
            atlas.name = _decode_atlas_name(raw)
            at += 4 + 0x20
            continue

        if _tag(data, at, b"PGTE"):
            if at + 8 <= size:
                atlas.ref_width, atlas.ref_height = struct.unpack_from("<HH", data, at + 4)
            at += 8
            continue

        if not _tag(data, at, b"PGT2"):
            at += 8
            continue

        packed = _u32(data, at + 4)
        width = _i32(data, at + 8)
        height = _i32(data, at + 12)
        atlas.packed_size = packed
        atlas.width = width
        atlas.height = height

        if width <= 0 or height <= 0:
            doc.issues.append(
                Issue(
                    "warning",
                    "atlas_invalid_dimensions",
                    f"atlas {atlas_id} has invalid dimensions {width}x{height}",
                )
            )
            break

        format_bytes = data[at + 16 : at + 20] if at + 20 <= size else b""
        atlas.format_bytes = format_bytes
        atlas.format_label = _format_label(format_bytes)
        surface = expected_surface_size(format_bytes, width, height)
        atlas.surface_bytes = surface

        if surface == 0 or surface + 128 > MAX_SURFACE_BYTES:
            doc.issues.append(
                Issue(
                    "warning",
                    "atlas_unsupported_or_too_large",
                    f"atlas {atlas_id} uses format {atlas.format_label} at {width}x{height}; "
                    "PatReader would not produce a DDS for it",
                )
            )
            break

        if packed == surface + 128:
            atlas.storage = "direct"
            stream_at = at + 28
            stream_len = surface + 128
            atlas.data_offset = stream_at
            atlas.stream_bytes = stream_len
            atlas.plain_bytes = stream_len
            if stream_at + stream_len <= size:
                dds = data[stream_at : stream_at + stream_len]
            else:
                doc.issues.append(
                    Issue(
                        "error",
                        "atlas_data_outside_file",
                        f"atlas {atlas_id} direct DDS data extends beyond the file",
                    )
                )
            break

        atlas.storage = "rle"
        stream_len = _u32(data, at + 36) if at + 40 <= size else 0
        plain_len = _u32(data, at + 40) if at + 44 <= size else 0
        stream_at = at + 44
        atlas.data_offset = stream_at
        atlas.stream_bytes = stream_len
        atlas.plain_bytes = plain_len

        if 128 < plain_len <= MAX_SURFACE_BYTES:
            if stream_at > size:
                doc.issues.append(
                    Issue(
                        "error",
                        "atlas_data_outside_file",
                        f"atlas {atlas_id} RLE stream starts beyond the file",
                    )
                )
            else:
                decoded, info = rle_decode(data, stream_at, stream_len, plain_len)
                atlas.rle_complete = info.complete
                atlas.rle_written = info.written
                atlas.rle_consumed = info.consumed
                if not info.within_stream:
                    doc.issues.append(
                        Issue(
                            "warning",
                            "rle_stream_truncated",
                            f"atlas {atlas_id} RLE stream declares {stream_len} bytes but "
                            f"the file ends first (consumed {info.consumed})",
                        )
                    )
                if not info.complete:
                    doc.issues.append(
                        Issue(
                            "error",
                            "rle_incomplete",
                            f"atlas {atlas_id} RLE stream produced {info.written} of "
                            f"{plain_len} plain bytes",
                        )
                    )
                if decoded:
                    dds = decoded
        else:
            doc.issues.append(
                Issue(
                    "warning",
                    "atlas_plain_length_out_of_range",
                    f"atlas {atlas_id} plain length {plain_len} is outside "
                    f"129..{MAX_SURFACE_BYTES}; PatReader skips it",
                )
            )
        break

    if dds:
        atlas.dds = dds
        _check_dds(atlas, doc)
    else:
        doc.issues.append(
            Issue(
                "warning",
                "atlas_without_dds",
                f"atlas {atlas_id} ({atlas.name or 'unnamed'}) yielded no DDS payload",
            )
        )

    after = (stream_at + stream_len) if (stream_at != 0 and stream_len != 0) else at
    next_at = _resync(data, after, ATLAS_TAGS)
    doc.atlases.append(atlas)
    return next_at


def parse_pat(data: bytes, *, source: str = "<bytes>") -> PatDocument:
    """Parse ``PAniDataFile`` bytes into a structural document."""

    size = len(data)
    issues: list[Issue] = []
    signature_ok = size >= BODY_OFFSET and data[: len(SIGNATURE)] == SIGNATURE
    if not signature_ok:
        issues.append(
            Issue(
                "error",
                "missing_signature",
                f"file does not start with the {SIGNATURE.decode('ascii')!r} signature",
            )
        )

    doc = PatDocument(
        source=source,
        file_size=size,
        sha256=hashlib.sha256(data).hexdigest(),
        signature_ok=signature_ok,
        saw_end=False,
        trailing_bytes=0,
        patterns=[],
        parts={},
        atlases=[],
        issues=issues,
    )

    if size < BODY_OFFSET:
        doc.issues.append(
            Issue(
                "error",
                "file_too_short",
                f"file is {size} bytes; the PAT body starts at {BODY_OFFSET:#x}",
            )
        )
        return doc

    at = BODY_OFFSET
    if _tag(data, at, b"_STR"):
        at += 4

    while at + 8 <= size and _tag(data, at, b"P_ST"):
        at = _read_pattern(data, doc, at + 8)

    steps = 0
    max_steps = size + 64
    while at + 8 <= size:
        steps += 1
        if steps > max_steps:
            doc.issues.append(
                Issue(
                    "error",
                    "parser_step_limit",
                    "top-level parser exceeded its step limit",
                )
            )
            break
        if _tag(data, at, b"_END"):
            doc.saw_end = True
            at += 4
            break
        if _tag(data, at, b"PPST"):
            at = _read_part(data, doc, at + 8, _i32(data, at + 4))
            continue
        if _tag(data, at, b"PGST"):
            at = _read_atlas(data, doc, at + 8, _i32(data, at + 4))
            continue
        next_at = _resync(data, at, TOP_TAGS)
        if next_at <= at:
            break
        at = next_at

    # PatReader's top-level loop requires at + 8 <= size, so a final 4-byte
    # ``_END`` at EOF is not consumed there. Recognise it here for validation.
    if not doc.saw_end and at + 4 <= size and _tag(data, at, b"_END"):
        doc.saw_end = True
        at += 4

    if doc.saw_end:
        doc.trailing_bytes = size - at
        if doc.trailing_bytes > 0:
            doc.issues.append(
                Issue(
                    "warning",
                    "trailing_bytes_after_end",
                    f"{doc.trailing_bytes} byte(s) follow the _END marker",
                )
            )
    else:
        doc.issues.append(
            Issue(
                "warning",
                "missing_end_marker",
                f"parser stopped at {at:#x} of {size:#x} bytes without reaching _END",
            )
        )

    if not doc.patterns and not doc.parts and not doc.atlases:
        doc.issues.append(
            Issue(
                "error",
                "no_pat_blocks",
                "no PAT patterns, parts or atlases were found",
            )
        )

    return doc


def load_pat(path: str | os.PathLike[str], *, max_bytes: int = MAX_PAT_BYTES) -> PatDocument:
    pat_path = Path(path)
    try:
        size = pat_path.stat().st_size
    except OSError as exc:
        raise PatError(f"cannot access {pat_path}: {exc}") from exc
    if size > max_bytes:
        raise PatError(f"{pat_path} is {size} bytes, above the {max_bytes}-byte limit")
    try:
        data = pat_path.read_bytes()
    except OSError as exc:
        raise PatError(f"cannot read {pat_path}: {exc}") from exc
    doc = parse_pat(data, source=str(pat_path))
    doc.path = pat_path
    return doc


# ------------------------------------------------------------------ extraction
def _safe_dds_name(raw_name: str, atlas_id: int, used: set[str]) -> str:
    base = raw_name.replace("\\", "/").split("/")[-1]
    base = _SAFE_FILENAME.sub("_", base).strip(" .")
    if not base:
        base = f"atlas_{atlas_id}"
    if not base.lower().endswith(".dds"):
        base += ".dds"
    candidate = base
    if candidate.lower() in used:
        stem = candidate[:-4]
        candidate = f"{stem}_{atlas_id}.dds"
        counter = 2
        while candidate.lower() in used:
            candidate = f"{stem}_{atlas_id}_{counter}.dds"
            counter += 1
    used.add(candidate.lower())
    return candidate


def extract_dds(
    doc: PatDocument,
    out_dir: str | os.PathLike[str],
    *,
    force: bool = False,
) -> dict[str, Any]:
    """Write the DDS payload of every atlas that has one into ``out_dir``.

    Returns ``{"extracted": [...], "skipped": [...]}``. Existing files are
    never overwritten unless ``force`` is true.
    """

    target_dir = Path(out_dir)
    if target_dir.exists() and not target_dir.is_dir():
        raise PatExtractionError(f"output path is not a directory: {target_dir}")

    plan: list[tuple[Atlas, Path]] = []
    skipped: list[dict[str, Any]] = []
    used_names: set[str] = set()

    for atlas in doc.atlases:
        if not atlas.dds:
            skipped.append({"atlas_id": atlas.id, "name": atlas.name, "reason": "no DDS payload"})
            continue
        filename = _safe_dds_name(atlas.name, atlas.id, used_names)
        out_path = target_dir / filename
        if out_path.exists() and not force:
            raise PatExtractionError(
                f"output already exists (use --force to replace): {out_path}"
            )
        plan.append((atlas, out_path))

    target_dir.mkdir(parents=True, exist_ok=True)
    extracted: list[dict[str, Any]] = []
    for atlas, out_path in plan:
        assert atlas.dds is not None
        temp_path = out_path.with_name(out_path.name + ".part")
        try:
            temp_path.write_bytes(atlas.dds)
            os.replace(temp_path, out_path)
        except OSError as exc:
            raise PatExtractionError(f"failed to write {out_path}: {exc}") from exc
        finally:
            if temp_path.exists():
                try:
                    temp_path.unlink()
                except OSError:
                    pass
        extracted.append(
            {
                "atlas_id": atlas.id,
                "name": atlas.name,
                "output": str(out_path),
                "bytes_written": len(atlas.dds),
                "sha256": atlas.dds_sha256,
                "storage": atlas.storage,
                "rle_complete": atlas.rle_complete,
                "dds_header_ok": atlas.dds_header_ok,
            }
        )

    return {"extracted": extracted, "skipped": skipped}
