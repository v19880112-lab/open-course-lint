import pytest

from course_lint.config import Config, ConfigError, load_config
from course_lint.models import Severity


def test_default_config_supports_bilingual_headings_and_rule_severities() -> None:
    config = Config.default()

    assert config.heading_aliases["objectives"] == (
        "學習目標",
        "Learning Objectives",
    )
    assert config.heading_aliases["practice"] == ("練習", "Practice")
    assert config.heading_aliases["evidence"] == ("成果證據", "Evidence")
    assert config.heading_aliases["references"] == ("來源", "References")
    assert config.severity_for("OCL001") is Severity.ERROR
    assert config.severity_for("OCL005") is Severity.WARNING


def test_load_config_merges_custom_paths_headings_and_rule_overrides(tmp_path) -> None:
    config_path = tmp_path / "course-lint.yml"
    config_path.write_text(
        """
paths:
  - lessons/**/*.md
exclude:
  - lessons/drafts/**
headings:
  evidence:
    - 學習產出
rules:
  OCL005: error
  OCL008: off
""".strip(),
        encoding="utf-8",
    )

    config = load_config(config_path)

    assert config.paths == ("lessons/**/*.md",)
    assert config.exclude == ("lessons/drafts/**",)
    assert config.heading_aliases["evidence"] == (
        "成果證據",
        "Evidence",
        "學習產出",
    )
    assert config.severity_for("OCL005") is Severity.ERROR
    assert config.severity_for("OCL008") is None


def test_load_config_rejects_unknown_severity_with_actionable_message(tmp_path) -> None:
    config_path = tmp_path / "course-lint.yml"
    config_path.write_text("rules:\n  OCL001: fatal\n", encoding="utf-8")

    with pytest.raises(ConfigError, match="OCL001.*error, warning, or off"):
        load_config(config_path)


@pytest.mark.parametrize(
    ("contents", "message"),
    [
        ("- not-a-mapping\n", "top level must be a mapping"),
        ("paths: lesson.md\n", "paths must be a list of strings"),
        ("headings:\n  unknown: [Other]\n", "Unknown heading group"),
        ("rules:\n  OCL999: warning\n", "Unknown rule"),
    ],
)
def test_load_config_rejects_invalid_shapes(tmp_path, contents, message) -> None:
    config_path = tmp_path / "course-lint.yml"
    config_path.write_text(contents, encoding="utf-8")

    with pytest.raises(ConfigError, match=message):
        load_config(config_path)


def test_load_config_wraps_invalid_yaml(tmp_path) -> None:
    config_path = tmp_path / "course-lint.yml"
    config_path.write_text("rules: [\n", encoding="utf-8")

    with pytest.raises(ConfigError, match="Invalid YAML"):
        load_config(config_path)
