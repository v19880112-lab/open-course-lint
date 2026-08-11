from dataclasses import FrozenInstanceError

import pytest

from course_lint import Diagnostic, Severity


def test_diagnostic_exposes_stable_immutable_fields() -> None:
    diagnostic = Diagnostic(
        rule_id="OCL001",
        severity=Severity.ERROR,
        message="Missing learning objectives section.",
        path="lessons/intro.md",
        line=1,
        column=1,
    )

    assert diagnostic.rule_id == "OCL001"
    assert diagnostic.severity is Severity.ERROR
    assert diagnostic.message == "Missing learning objectives section."
    assert diagnostic.path == "lessons/intro.md"
    assert diagnostic.line == 1
    assert diagnostic.column == 1

    with pytest.raises(FrozenInstanceError):
        diagnostic.line = 2  # type: ignore[misc]
