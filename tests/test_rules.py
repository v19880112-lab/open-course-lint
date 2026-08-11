from pathlib import Path

from course_lint.config import Config
from course_lint.engine import lint_text


def test_complete_english_lesson_has_no_diagnostics(tmp_path: Path) -> None:
    markdown = """# Introduction

## Learning Objectives

- Explain the linter's purpose.

## Practice

- Run the linter on a lesson.

## Evidence

- Save the passing report.

## References

- [Project documentation](https://example.com/docs)
"""

    diagnostics = lint_text(markdown, "lessons/intro.md", tmp_path, Config.default())

    assert diagnostics == []


def test_missing_required_sections_are_reported_as_errors(tmp_path: Path) -> None:
    diagnostics = lint_text(
        "# 只有標題\n",
        "lessons/empty.md",
        tmp_path,
        Config.default(),
    )

    assert [(item.rule_id, item.severity.value) for item in diagnostics] == [
        ("OCL001", "error"),
        ("OCL002", "error"),
        ("OCL003", "error"),
        ("OCL005", "warning"),
    ]
    assert all(item.path == "lessons/empty.md" for item in diagnostics)
    assert all((item.line, item.column) == (1, 1) for item in diagnostics)


def test_empty_required_section_is_reported_at_its_heading(tmp_path: Path) -> None:
    markdown = """# 課程

## 學習目標

## 練習

- 完成練習。

## 成果證據

- 提交作品。

## 來源

- [文件](https://example.com)
"""

    diagnostics = lint_text(markdown, "lesson.md", tmp_path, Config.default())

    assert [(item.rule_id, item.line) for item in diagnostics] == [("OCL004", 3)]
    assert diagnostics[0].message == "Learning objectives section is empty."


def test_required_sections_warn_when_content_is_not_a_list(tmp_path: Path) -> None:
    markdown = """# Course

## Learning Objectives
Explain the topic.

## Practice
Complete the exercise.

## Evidence
Submit the result.

## References
- [Source](https://example.com)
"""

    diagnostics = lint_text(markdown, "lesson.md", tmp_path, Config.default())

    assert [(item.rule_id, item.line, item.severity.value) for item in diagnostics] == [
        ("OCL008", 3, "warning"),
        ("OCL008", 6, "warning"),
        ("OCL008", 9, "warning"),
    ]


def test_headings_inside_fenced_code_do_not_satisfy_required_sections(tmp_path: Path) -> None:
    markdown = """# Markdown 範例

```markdown
## 學習目標
- 這只是範例，不是本課內容。
## 練習
- 同樣是範例。
## 成果證據
- 同樣是範例。
## 來源
- 同樣是範例。
```
"""

    diagnostics = lint_text(markdown, "example.md", tmp_path, Config.default())

    assert [item.rule_id for item in diagnostics] == [
        "OCL001",
        "OCL002",
        "OCL003",
        "OCL005",
    ]


def test_missing_local_assets_and_empty_image_alt_text_are_reported(tmp_path: Path) -> None:
    markdown = """# Course

## Learning Objectives
- Explain the topic.

## Practice
- Review ![](assets/missing.png).
- Open the [worksheet](worksheet.md).

## Evidence
- Submit notes.

## References
- [External source](https://example.com/source)
"""

    diagnostics = lint_text(markdown, "lessons/intro.md", tmp_path, Config.default())

    assert [(item.rule_id, item.line) for item in diagnostics] == [
        ("OCL006", 7),
        ("OCL007", 7),
        ("OCL006", 8),
    ]


def test_nested_headings_and_existing_local_assets_are_accepted(tmp_path: Path) -> None:
    asset = tmp_path / "lessons" / "assets" / "diagram.png"
    asset.parent.mkdir(parents=True)
    asset.write_bytes(b"not-decoded-by-the-linter")
    markdown = """# Course
## Learning Objectives
### Concepts
- Explain the model.
## Practice
### Guided exercise
- Review ![model](assets/diagram.png).
## Evidence
- Submit notes.
## References
- [Source](https://example.com)
"""

    diagnostics = lint_text(markdown, "lessons/intro.md", tmp_path, Config.default())

    assert diagnostics == []
