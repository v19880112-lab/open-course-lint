from __future__ import annotations

import json
from collections.abc import Sequence

from .models import Diagnostic


def format_diagnostics(diagnostics: Sequence[Diagnostic], output_format: str) -> str:
    """Format diagnostics for a supported output consumer."""

    if output_format == "text":
        return "\n".join(
            f"{item.path}:{item.line}:{item.column}: "
            f"{item.severity.value} {item.rule_id} {item.message}"
            for item in diagnostics
        )
    if output_format == "json":
        return json.dumps(
            [
                {
                    "rule_id": item.rule_id,
                    "severity": item.severity.value,
                    "message": item.message,
                    "path": item.path,
                    "line": item.line,
                    "column": item.column,
                }
                for item in diagnostics
            ],
            ensure_ascii=False,
            indent=2,
        )
    if output_format == "github":
        return "\n".join(_format_github(item) for item in diagnostics)
    raise ValueError(f"Unsupported output format: {output_format}")


def _format_github(diagnostic: Diagnostic) -> str:
    properties = (
        f"file={_escape_github_property(diagnostic.path)},"
        f"line={diagnostic.line},"
        f"col={diagnostic.column},"
        f"title={_escape_github_property(diagnostic.rule_id)}"
    )
    return (
        f"::{diagnostic.severity.value} {properties}::"
        f"{_escape_github_data(diagnostic.message)}"
    )


def _escape_github_data(value: str) -> str:
    return value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def _escape_github_property(value: str) -> str:
    return _escape_github_data(value).replace(":", "%3A").replace(",", "%2C")
