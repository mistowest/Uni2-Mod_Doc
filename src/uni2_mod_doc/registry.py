"""Load and validate the resource-format registry."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .errors import RegistryError
from .issues import Issue

REGISTRY_RELATIVE = Path("schemas/resource-formats/registry.json")
CONFIDENCE_LEVELS = (
    "confirmed",
    "strongly_supported",
    "experimental",
    "unknown",
    "unsupported",
)
_REQUIRED_ENTRY_KEYS = ("id", "name", "metadata", "confidence", "tooling", "spec")
_REQUIRED_METADATA_KEYS = (
    "id",
    "name",
    "category",
    "confidence",
    "summary",
    "specification",
    "tooling",
    "evidence",
    "limits",
    "reconstruction_implied",
)


def registry_path(root: str | Path) -> Path:
    return Path(root) / REGISTRY_RELATIVE


def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise RegistryError(f"cannot read {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise RegistryError(f"invalid JSON in {path}: {exc}") from exc


def load_registry(root: str | Path) -> dict[str, Any]:
    path = registry_path(root)
    data = _load_json(path)
    if not isinstance(data, dict):
        raise RegistryError(f"{path} must contain a JSON object")
    return data


def _resolve_inside(base: Path, relative: str) -> Path | None:
    if not isinstance(relative, str) or not relative:
        return None
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        return None
    resolved = (base / candidate).resolve()
    try:
        resolved.relative_to(base.resolve())
    except ValueError:
        return None
    return resolved


def _spec_exists(root: Path, spec: str) -> bool:
    if not isinstance(spec, str) or not spec:
        return False
    path_part = spec.split("#", 1)[0]
    resolved = _resolve_inside(root, path_part)
    return resolved is not None and resolved.is_file()


def validate_registry(root: str | Path) -> list[Issue]:
    """Return validation issues for the registry and per-format metadata."""

    root_path = Path(root)
    issues: list[Issue] = []
    path = registry_path(root_path)
    if not path.is_file():
        return [Issue("error", "registry_missing", f"missing registry: {REGISTRY_RELATIVE}")]

    try:
        registry = load_registry(root_path)
    except RegistryError as exc:
        return [Issue("error", "registry_invalid_json", str(exc))]

    if registry.get("schema_version") != 1:
        issues.append(
            Issue(
                "error",
                "registry_schema_version",
                f"registry schema_version must be 1, got {registry.get('schema_version')!r}",
            )
        )

    levels = registry.get("confidence_levels")
    if not isinstance(levels, dict):
        issues.append(
            Issue("error", "registry_confidence_levels", "confidence_levels must be an object")
        )
        levels = {}
    else:
        missing_levels = [level for level in CONFIDENCE_LEVELS if level not in levels]
        if missing_levels:
            issues.append(
                Issue(
                    "error",
                    "registry_confidence_levels",
                    f"confidence_levels is missing: {', '.join(missing_levels)}",
                )
            )

    formats = registry.get("formats")
    if not isinstance(formats, list) or not formats:
        issues.append(
            Issue("error", "registry_formats", "formats must be a non-empty array")
        )
        return issues

    schema_dir = path.parent
    seen_ids: set[str] = set()

    for position, entry in enumerate(formats):
        label = f"formats[{position}]"
        if not isinstance(entry, dict):
            issues.append(Issue("error", "format_entry_type", f"{label} must be an object"))
            continue
        for key in _REQUIRED_ENTRY_KEYS:
            if key not in entry:
                issues.append(
                    Issue("error", "format_entry_missing_key", f"{label} is missing {key!r}")
                )

        format_id = entry.get("id")
        if not isinstance(format_id, str) or not format_id:
            issues.append(Issue("error", "format_id", f"{label} has an invalid id"))
            continue
        label = f"format {format_id!r}"
        if format_id in seen_ids:
            issues.append(Issue("error", "format_duplicate_id", f"duplicate format id {format_id!r}"))
        seen_ids.add(format_id)

        confidence = entry.get("confidence")
        if confidence not in CONFIDENCE_LEVELS:
            issues.append(
                Issue(
                    "error",
                    "format_confidence",
                    f"{label} has invalid confidence {confidence!r}",
                )
            )

        tooling = entry.get("tooling")
        if not isinstance(tooling, list) or not all(
            isinstance(item, str) and item for item in tooling
        ):
            issues.append(
                Issue("error", "format_tooling", f"{label} tooling must be an array of strings")
            )
            tooling = []

        spec = entry.get("spec")
        if not _spec_exists(root_path, spec):
            issues.append(
                Issue("error", "format_spec_missing", f"{label} spec does not exist: {spec!r}")
            )

        metadata_rel = entry.get("metadata")
        metadata_path = _resolve_inside(schema_dir, metadata_rel)
        if metadata_path is None:
            issues.append(
                Issue(
                    "error",
                    "format_metadata_path",
                    f"{label} metadata path is invalid: {metadata_rel!r}",
                )
            )
            continue
        if not metadata_path.is_file():
            issues.append(
                Issue(
                    "error",
                    "format_metadata_missing",
                    f"{label} metadata file does not exist: {metadata_rel!r}",
                )
            )
            continue
        try:
            metadata = _load_json(metadata_path)
        except RegistryError as exc:
            issues.append(Issue("error", "format_metadata_json", f"{label}: {exc}"))
            continue
        if not isinstance(metadata, dict):
            issues.append(
                Issue("error", "format_metadata_type", f"{label} metadata must be an object")
            )
            continue

        for key in _REQUIRED_METADATA_KEYS:
            if key not in metadata:
                issues.append(
                    Issue(
                        "error",
                        "format_metadata_key",
                        f"{label} metadata is missing {key!r}",
                    )
                )

        if metadata.get("id") != format_id:
            issues.append(
                Issue(
                    "error",
                    "format_metadata_id",
                    f"{label} metadata id {metadata.get('id')!r} does not match registry",
                )
            )
        if metadata.get("confidence") != confidence:
            issues.append(
                Issue(
                    "error",
                    "format_metadata_confidence",
                    f"{label} metadata confidence {metadata.get('confidence')!r} "
                    f"does not match registry {confidence!r}",
                )
            )
        if metadata.get("confidence") not in CONFIDENCE_LEVELS:
            issues.append(
                Issue(
                    "error",
                    "format_metadata_confidence_value",
                    f"{label} metadata has invalid confidence {metadata.get('confidence')!r}",
                )
            )
        if metadata.get("name") != entry.get("name"):
            issues.append(
                Issue(
                    "error",
                    "format_metadata_name",
                    f"{label} metadata name {metadata.get('name')!r} does not match registry",
                )
            )

        spec_meta = metadata.get("specification")
        if spec_meta != spec:
            issues.append(
                Issue(
                    "error",
                    "format_metadata_spec",
                    f"{label} metadata specification {spec_meta!r} does not match registry {spec!r}",
                )
            )
        if not _spec_exists(root_path, spec_meta):
            issues.append(
                Issue(
                    "error",
                    "format_metadata_spec_missing",
                    f"{label} metadata specification does not exist: {spec_meta!r}",
                )
            )

        if metadata.get("reconstruction_implied") is not False:
            issues.append(
                Issue(
                    "error",
                    "format_reconstruction_implied",
                    f"{label} must declare reconstruction_implied=false",
                )
            )

        if not isinstance(metadata.get("summary"), str) or not metadata["summary"].strip():
            issues.append(
                Issue("error", "format_metadata_summary", f"{label} summary must be non-empty text")
            )
        evidence = metadata.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            issues.append(
                Issue(
                    "error",
                    "format_metadata_evidence",
                    f"{label} evidence must be a non-empty array",
                )
            )
        limits = metadata.get("limits")
        if not isinstance(limits, list) or not limits:
            issues.append(
                Issue("error", "format_metadata_limits", f"{label} limits must be a non-empty array")
            )

        meta_tooling = metadata.get("tooling")
        if not isinstance(meta_tooling, dict):
            issues.append(
                Issue("error", "format_metadata_tooling", f"{label} tooling must be an object")
            )
        else:
            claims = [
                key
                for key, value in meta_tooling.items()
                if isinstance(value, bool) and value
            ]
            if claims and not tooling:
                issues.append(
                    Issue(
                        "error",
                        "format_tooling_mismatch",
                        f"{label} metadata claims tooling {claims} but registry tooling is empty",
                    )
                )
            if not claims and tooling:
                issues.append(
                    Issue(
                        "error",
                        "format_tooling_mismatch",
                        f"{label} registry lists tooling {tooling} but metadata claims none",
                    )
                )
            for forbidden in ("write", "reconstruct"):
                if meta_tooling.get(forbidden) is True:
                    issues.append(
                        Issue(
                            "error",
                            "format_tooling_forbidden",
                            f"{label} claims {forbidden}=true, which this foundation release does not support",
                        )
                    )

    return issues


def get_format(root: str | Path, format_id: str) -> dict[str, Any]:
    """Return one registry entry and its full metadata document."""

    root_path = Path(root)
    registry = load_registry(root_path)
    schema_dir = registry_path(root_path).parent
    for entry in registry.get("formats", []):
        if not isinstance(entry, dict) or entry.get("id") != format_id:
            continue
        metadata_rel = entry.get("metadata", "")
        metadata_path = _resolve_inside(schema_dir, metadata_rel)
        if metadata_path is None or not metadata_path.is_file():
            raise RegistryError(
                f"missing metadata for format {format_id!r}: {metadata_rel!r}"
            )
        return {
            "root": str(root_path),
            "entry": entry,
            "metadata_file": metadata_rel,
            "metadata": _load_json(metadata_path),
        }
    raise RegistryError(f"unknown format id: {format_id!r}")


def list_formats(root: str | Path) -> list[dict[str, Any]]:
    """Return registry entries enriched with metadata tooling flags."""

    root_path = Path(root)
    registry = load_registry(root_path)
    schema_dir = registry_path(root_path).parent
    result: list[dict[str, Any]] = []
    for entry in registry.get("formats", []):
        metadata_path = _resolve_inside(schema_dir, entry.get("metadata", ""))
        if metadata_path is None or not metadata_path.is_file():
            raise RegistryError(f"missing metadata for format {entry.get('id')!r}")
        metadata = _load_json(metadata_path)
        result.append(
            {
                "id": entry["id"],
                "name": entry["name"],
                "confidence": entry["confidence"],
                "tooling": entry["tooling"],
                "spec": entry["spec"],
                "summary": metadata.get("summary", ""),
                "metadata": str(entry["metadata"]),
            }
        )
    return result
