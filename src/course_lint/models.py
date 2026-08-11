from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Severity(StrEnum):
    """Severity assigned to a lint diagnostic."""

    ERROR = "error"
    WARNING = "warning"


@dataclass(frozen=True, slots=True)
class Diagnostic:
    """A stable, source-located lint result."""

    rule_id: str
    severity: Severity
    message: str
    path: str
    line: int
    column: int
