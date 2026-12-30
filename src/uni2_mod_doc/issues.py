"""Structured validation findings shared by readers and repository checks."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Issue:
    """A single validation finding.

    ``severity`` is ``"error"`` or ``"warning"``. ``code`` is a stable
    machine-readable identifier; ``message`` is for humans.
    """

    severity: str
    code: str
    message: str

    def __post_init__(self) -> None:
        if self.severity not in ("error", "warning"):
            raise ValueError(f"unsupported issue severity: {self.severity!r}")

    @property
    def is_error(self) -> bool:
        return self.severity == "error"

    def to_dict(self) -> dict[str, Any]:
        return {"severity": self.severity, "code": self.code, "message": self.message}


def errors(issues: list[Issue]) -> list[Issue]:
    return [issue for issue in issues if issue.is_error]


def warnings(issues: list[Issue]) -> list[Issue]:
    return [issue for issue in issues if not issue.is_error]
