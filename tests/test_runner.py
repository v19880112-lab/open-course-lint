from pathlib import Path

import pytest

from course_lint import lint_paths
from course_lint.config import Config, load_config
from course_lint.runner import LintInputError


def test_lint_paths_returns_source_relative_diagnostics_for_explicit_file(
    tmp_path: Path,
    monkeypatch,
) -> None:
    lesson = tmp_path / "lessons" / "empty.md"
    lesson.parent.mkdir()
    lesson.write_text("# Empty lesson\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    diagnostics = lint_paths([lesson], Config.default())

    assert [item.rule_id for item in diagnostics] == [
        "OCL001",
        "OCL002",
        "OCL003",
        "OCL005",
    ]
    assert {item.path for item in diagnostics} == {"lessons/empty.md"}


def test_empty_input_discovers_configured_globs_and_honors_excludes(
    tmp_path: Path,
    monkeypatch,
) -> None:
    kept = tmp_path / "lessons" / "kept.md"
    skipped = tmp_path / "lessons" / "drafts" / "skip.md"
    skipped.parent.mkdir(parents=True)
    kept.write_text("# Kept\n", encoding="utf-8")
    skipped.write_text("# Skip\n", encoding="utf-8")
    config_path = tmp_path / "course-lint.yml"
    config_path.write_text(
        "paths:\n  - lessons/**/*.md\nexclude:\n  - lessons/drafts/**\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)

    diagnostics = lint_paths([], load_config(config_path))

    assert len(diagnostics) == 4
    assert {item.path for item in diagnostics} == {"lessons/kept.md"}


def test_rule_overrides_change_runtime_severity_and_can_disable_rule(
    tmp_path: Path,
    monkeypatch,
) -> None:
    lesson = tmp_path / "lesson.md"
    lesson.write_text("# Empty\n", encoding="utf-8")
    config_path = tmp_path / "course-lint.yml"
    config_path.write_text(
        "rules:\n  OCL001: warning\n  OCL002: off\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)

    diagnostics = lint_paths([lesson], load_config(config_path))

    assert [(item.rule_id, item.severity.value) for item in diagnostics] == [
        ("OCL001", "warning"),
        ("OCL003", "error"),
        ("OCL005", "warning"),
    ]


def test_missing_explicit_input_raises_runtime_error(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)

    with pytest.raises(LintInputError, match="does not exist"):
        lint_paths(["missing.md"], Config.default())


def test_non_utf8_markdown_raises_actionable_runtime_error(tmp_path: Path, monkeypatch) -> None:
    lesson = tmp_path / "lesson.md"
    lesson.write_bytes(b"\xff\xfe")
    monkeypatch.chdir(tmp_path)

    with pytest.raises(LintInputError, match="UTF-8.*lesson.md"):
        lint_paths([lesson], Config.default())


def test_repeated_explicit_globs_that_match_the_same_file_are_valid(
    tmp_path: Path, monkeypatch
) -> None:
    (tmp_path / "lesson.md").write_text("# Lesson\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    diagnostics = lint_paths(["*.md", "lesson.*"], Config.default())

    assert diagnostics


def test_configured_globs_with_no_matches_raise_runtime_error(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.chdir(tmp_path)

    with pytest.raises(LintInputError, match="No Markdown files"):
        lint_paths([], Config.default())
