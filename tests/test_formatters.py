import json

from course_lint.formatters import format_diagnostics
from course_lint.models import Diagnostic, Severity


def test_json_formatter_emits_public_diagnostic_fields() -> None:
    diagnostic = Diagnostic(
        "OCL001",
        Severity.ERROR,
        "Missing learning objectives section.",
        "lessons/intro.md",
        2,
        1,
    )

    payload = json.loads(format_diagnostics([diagnostic], "json"))

    assert payload == [
        {
            "rule_id": "OCL001",
            "severity": "error",
            "message": "Missing learning objectives section.",
            "path": "lessons/intro.md",
            "line": 2,
            "column": 1,
        }
    ]


def test_text_formatter_is_compact_and_source_located() -> None:
    diagnostic = Diagnostic(
        "OCL005",
        Severity.WARNING,
        "Missing references section.",
        "lesson.md",
        1,
        1,
    )

    output = format_diagnostics([diagnostic], "text")

    assert output == "lesson.md:1:1: warning OCL005 Missing references section."


def test_github_formatter_escapes_command_data_and_properties() -> None:
    diagnostic = Diagnostic(
        "OCL001",
        Severity.ERROR,
        "100% incomplete\nReview it.",
        "lessons/a,b.md",
        2,
        1,
    )

    output = format_diagnostics([diagnostic], "github")

    assert output == (
        "::error file=lessons/a%2Cb.md,line=2,col=1,title=OCL001::"
        "100%25 incomplete%0AReview it."
    )
