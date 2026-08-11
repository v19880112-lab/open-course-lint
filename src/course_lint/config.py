from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

import yaml

from .models import Severity


class ConfigError(ValueError):
    """Raised when a configuration file cannot be interpreted safely."""


DEFAULT_HEADINGS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {
        "objectives": ("學習目標", "Learning Objectives"),
        "practice": ("練習", "Practice"),
        "evidence": ("成果證據", "Evidence"),
        "references": ("來源", "References"),
    }
)

DEFAULT_RULES: Mapping[str, Severity | None] = MappingProxyType(
    {
        "OCL001": Severity.ERROR,
        "OCL002": Severity.ERROR,
        "OCL003": Severity.ERROR,
        "OCL004": Severity.ERROR,
        "OCL005": Severity.WARNING,
        "OCL006": Severity.ERROR,
        "OCL007": Severity.WARNING,
        "OCL008": Severity.WARNING,
    }
)


@dataclass(frozen=True, slots=True)
class Config:
    """Resolved configuration used by the linter."""

    paths: tuple[str, ...]
    exclude: tuple[str, ...]
    heading_aliases: Mapping[str, tuple[str, ...]]
    rules: Mapping[str, Severity | None]

    @classmethod
    def default(cls) -> Config:
        return cls(
            paths=("**/*.md", "*.md"),
            exclude=(
                ".github/**",
                "CHANGELOG.md",
                "CODE_OF_CONDUCT.md",
                "CONTRIBUTING.md",
                "SECURITY.md",
            ),
            heading_aliases=DEFAULT_HEADINGS,
            rules=DEFAULT_RULES,
        )

    def severity_for(self, rule_id: str) -> Severity | None:
        return self.rules.get(rule_id)


def load_config(path: Path | None = None) -> Config:
    """Load and merge a YAML configuration with the built-in defaults."""

    default = Config.default()
    if path is None:
        return default

    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as error:
        raise ConfigError(f"Invalid YAML in {path}: {error}") from error
    except OSError as error:
        raise ConfigError(f"Could not read configuration {path}: {error}") from error
    if not isinstance(raw, dict):
        raise ConfigError("Configuration top level must be a mapping.")

    paths = _string_list(raw.get("paths", default.paths), "paths")
    exclude = _string_list(raw.get("exclude", default.exclude), "exclude")

    headings = {name: tuple(aliases) for name, aliases in default.heading_aliases.items()}
    heading_overrides = raw.get("headings", {})
    if not isinstance(heading_overrides, dict):
        raise ConfigError("headings must be a mapping.")
    for name, aliases in heading_overrides.items():
        if name not in headings:
            raise ConfigError(f"Unknown heading group: {name}")
        aliases = _string_list(aliases, f"headings.{name}")
        headings[name] = tuple(dict.fromkeys((*headings.get(name, ()), *aliases)))

    rules = dict(default.rules)
    rule_overrides = raw.get("rules", {})
    if not isinstance(rule_overrides, dict):
        raise ConfigError("rules must be a mapping.")
    for rule_id, value in rule_overrides.items():
        if rule_id not in rules:
            raise ConfigError(f"Unknown rule: {rule_id}")
        if value in ("off", False):
            rules[rule_id] = None
            continue
        try:
            rules[rule_id] = Severity(value)
        except ValueError as error:
            raise ConfigError(
                f"Rule {rule_id} severity must be error, warning, or off."
            ) from error

    return Config(
        paths=paths,
        exclude=exclude,
        heading_aliases=MappingProxyType(headings),
        rules=MappingProxyType(rules),
    )


def _string_list(value: object, name: str) -> tuple[str, ...]:
    if not isinstance(value, (list, tuple)) or not all(
        isinstance(item, str) for item in value
    ):
        raise ConfigError(f"{name} must be a list of strings.")
    return tuple(value)
