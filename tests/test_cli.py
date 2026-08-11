
from course_lint.cli import main

VALID = """# Lesson
## Learning Objectives
- Learn
## Practice
- Try
## Evidence
- Show
## References
- [Source](https://example.com)
"""


def test_cli_returns_zero_for_valid_lesson(tmp_path, monkeypatch, capsys) -> None:
    lesson = tmp_path / "lesson.md"
    lesson.write_text(VALID, encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    assert main(["lesson.md"]) == 0
    assert capsys.readouterr().out == ""


def test_cli_returns_one_and_json_for_errors(tmp_path, monkeypatch, capsys) -> None:
    lesson = tmp_path / "lesson.md"
    lesson.write_text("# Lesson\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    assert main(["lesson.md", "--format", "json"]) == 1
    output = capsys.readouterr().out
    assert '"rule_id": "OCL001"' in output


def test_cli_returns_zero_for_warnings_only(tmp_path, monkeypatch, capsys) -> None:
    lesson = tmp_path / "lesson.md"
    lesson.write_text(
        VALID.replace("## References\n- [Source](https://example.com)\n", ""),
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)

    assert main(["lesson.md"]) == 0
    assert "warning OCL005" in capsys.readouterr().out


def test_cli_returns_two_for_invalid_configuration(tmp_path, monkeypatch, capsys) -> None:
    (tmp_path / "lesson.md").write_text(VALID, encoding="utf-8")
    (tmp_path / "course-lint.yml").write_text("rules: [\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    assert main(["lesson.md"]) == 2
    assert "Invalid YAML" in capsys.readouterr().err


def test_cli_github_output_contains_line_annotation(tmp_path, monkeypatch, capsys) -> None:
    lesson = tmp_path / "lesson.md"
    lesson.write_text("# Lesson\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    assert main(["lesson.md", "--format", "github"]) == 1
    assert "::error file=lesson.md,line=1,col=1,title=OCL001::" in capsys.readouterr().out
