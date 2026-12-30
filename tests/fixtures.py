"""Synthetic, asset-free fixtures for tests.

These builders create tiny artificial archive indexes and PAniDataFile blobs
from the documented layouts. They contain no game data.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass
from pathlib import Path


# ------------------------------------------------------------------- archive
@dataclass(frozen=True)
class FixtureEntry:
    folder: str
    name: str
    data: bytes
    field0: int = 0
    field4: int = 0


def build_index_bytes(
    entries: list[FixtureEntry],
    *,
    archive_name: str = "Arc0",
    entry_size: int = 80,
    header_unknown: int = 0,
    folder_unknown1: int = 0,
    folder_unknown2: int = 0,
) -> bytes:
    if entry_size not in (80, 64):
        raise ValueError("entry_size must be 80 or 64")
    name_bytes = entry_size - 16

    folders: list[str] = []
    for entry in entries:
        if entry.folder not in folders:
            folders.append(entry.folder)

    header = (
        struct.pack("<III", len(folders), len(entries), header_unknown)
        + archive_name.encode("ascii").ljust(52, b"\0")[:52]
    )
    body = bytearray()
    for folder in folders:
        count = sum(1 for entry in entries if entry.folder == folder)
        body += struct.pack("<III", count, folder_unknown1, folder_unknown2)
        body += folder.encode("ascii").ljust(116, b"\0")[:116]

    offset = 0
    offsets: list[int] = []
    for entry in entries:
        offsets.append(offset)
        offset += len(entry.data)

    for entry, entry_offset in zip(entries, offsets):
        name_raw = entry.name.encode("ascii")
        if len(name_raw) > name_bytes:
            raise ValueError(f"entry name too long for {entry_size}-byte record: {entry.name!r}")
        body += struct.pack("<IIII", entry.field0, entry.field4, len(entry.data), entry_offset)
        body += name_raw.ljust(name_bytes, b"\0")

    return header + bytes(body)


def write_archive_fixture(
    root: Path,
    entries: list[FixtureEntry] | None = None,
    *,
    index_name: str = "Idx0",
    archive_name: str = "Arc0",
    entry_size: int = 80,
    extra_files: dict[str, bytes] | None = None,
) -> tuple[Path, Path, list[FixtureEntry]]:
    root.mkdir(parents=True, exist_ok=True)
    if entries is None:
        entries = [
            FixtureEntry("grpdat\\System", "hello.pat", b"HELLO-PAT-DATA", field4=11),
            FixtureEntry("grpdat\\System", "Second.bin", b"SECOND!", field4=12),
            FixtureEntry("data\\chr000", "chr000.ha6", b"\x01\x02\x03\x04", field4=13),
        ]

    archive = b"".join(entry.data for entry in entries)
    index = build_index_bytes(
        entries,
        archive_name=archive_name,
        entry_size=entry_size,
    )
    index_path = root / index_name
    archive_path = root / archive_name
    index_path.write_bytes(index)
    archive_path.write_bytes(archive)
    for name, content in (extra_files or {}).items():
        (root / name).write_bytes(content)
    return index_path, archive_path, entries


# ----------------------------------------------------------------------- PAT
def make_dds_header(
    width: int,
    height: int,
    *,
    fourcc: bytes | None = None,
    rgb_bits: int = 32,
) -> bytes:
    header = bytearray(128)
    header[0:4] = b"DDS "
    struct.pack_into("<I", header, 4, 124)
    struct.pack_into("<I", header, 8, 0x1007)
    struct.pack_into("<II", header, 12, height, width)
    struct.pack_into("<I", header, 76, 32)  # ddspf.dwSize
    if fourcc is None:
        struct.pack_into("<I", header, 80, 0x41)
        struct.pack_into("<I", header, 88, rgb_bits)
        if rgb_bits == 32:
            struct.pack_into("<IIII", header, 92, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
        elif rgb_bits == 16:
            struct.pack_into("<IIII", header, 92, 0xF800, 0x07E0, 0x001F, 0)
    else:
        struct.pack_into("<I", header, 80, 4)
        header[84:88] = fourcc
    struct.pack_into("<I", header, 108, 0x1000)
    return bytes(header)


def rle_encode(plain: bytes) -> bytes:
    out = bytearray()
    index = 0
    size = len(plain)
    while index < size:
        value = plain[index]
        end = index + 1
        while end < size and plain[end] == value and end - index < 255:
            end += 1
        run = end - index
        if value != 0 and run < 3:
            out.extend(plain[index:end])
        else:
            out.extend((0, value, run))
        index = end
    return bytes(out)


def _pana_pattern(name: str) -> bytes:
    raw_name = name.encode("cp932")
    body = bytearray()
    body += b"P_ST" + struct.pack("<I", 1)
    body += b"PANA" + bytes([len(raw_name)]) + raw_name
    body += b"PRST" + struct.pack("<i", 7)
    body += b"PRID" + struct.pack("<i", 1)
    body += b"PRXY" + struct.pack("<ii", 10, -20)
    body += b"PRZM" + struct.pack("<ff", 1.5, 0.5)
    body += b"PRCL" + struct.pack("<I", 0x11223344)
    body += b"PRPR" + struct.pack("<i", 3)
    body += b"PRAL" + bytes([2])
    body += b"PRA3" + struct.pack("<ifff", 0, 1.0, 2.0, 3.0)
    body += b"P_ED"
    return bytes(body)


def _part_block(part_id: int = 1, name: str = "part_test") -> bytes:
    raw_name = name.encode("cp932")
    return (
        b"PPST"
        + struct.pack("<i", part_id)
        + b"PPNA"
        + bytes([len(raw_name)])
        + raw_name
        + b"PPNM"
        + b"\0" * 32
        + b"PPUV"
        + struct.pack("<iiii", 1, 2, 3, 4)
        + b"PPCC"
        + struct.pack("<ii", 5, 6)
        + b"PPSS"
        + struct.pack("<ii", 7, 8)
        + b"PPTP"
        + struct.pack("<i", 0)
        + b"PPED"
    )


def _pgt2_direct(dds: bytes, width: int, height: int, fmt: int = 21) -> bytes:
    return (
        b"PGT2"
        + struct.pack("<I", len(dds))
        + struct.pack("<ii", width, height)
        + struct.pack("<I", fmt)
        + struct.pack("<II", 4, 3)
        + dds
    )


def _pgt2_rle(
    stream: bytes,
    plain_len: int,
    width: int,
    height: int,
    fmt: int,
) -> bytes:
    return (
        b"PGT2"
        + struct.pack("<I", len(stream) + 16)
        + struct.pack("<ii", width, height)
        + struct.pack("<I", fmt)
        + b"\0" * 16
        + struct.pack("<II", len(stream), plain_len)
        + stream
    )


def _atlas_block(atlas_id: int, name: str, pgt2: bytes) -> bytes:
    name_raw = name.encode("ascii", errors="replace")[:32].ljust(32, b"\0")
    return (
        b"PGST"
        + struct.pack("<i", atlas_id)
        + b"PGNM"
        + name_raw
        + b"PGTE"
        + b"\x00\x01\x00\x01"
        + pgt2
        + b"PGED"
    )


def build_pat_bytes(
    *,
    pattern_name: str = "combo_test",
    direct_name: str = "test.dds",
    rle_name: str = "rle.dds",
    with_rle: bool = True,
    with_direct: bool = True,
    rle_plain_override: bytes | None = None,
) -> bytes:
    """Build a minimal synthetic PAniDataFile blob.

    Direct atlas: 4x4 format 21 (4 bpp) with a 64-byte surface.
    RLE atlas: 4x4 format 23 (2 bpp) with a 32-byte surface (plain = 160 bytes).
    """

    blob = bytearray()
    blob += b"PAniDataFile".ljust(0x20, b"\0")
    blob += b"_STR"
    blob += _pana_pattern(pattern_name)
    blob += _part_block()

    if with_direct:
        dds = make_dds_header(4, 4) + bytes(range(64))
        blob += _atlas_block(0, direct_name, _pgt2_direct(dds, 4, 4))

    if with_rle:
        header = make_dds_header(4, 4, rgb_bits=16)
        surface = bytes([0] * 8 + [0x7F, 0xAA] * 12)  # 32 bytes, includes zero runs
        plain = header + surface
        if rle_plain_override is not None:
            plain = rle_plain_override
        stream = rle_encode(plain)
        blob += _atlas_block(
            1,
            rle_name,
            _pgt2_rle(stream, len(plain), 4, 4, 23),
        )

    blob += b"_END"
    return bytes(blob)
