from __future__ import annotations

import fnmatch
import glob
from collections.abc import Sequence
from pathlib import Path

from .config import Config
from .engine import lint_text
from .models import Diagnostic


class LintInputError(RuntimeError):
    """Raised when requested input cannot be discovered or read."""


def lint_paths(paths: Sequence[str | Path], config: Config) -> list[Diagnostic]:
    """Lint explicit Markdown paths relative to the current repository root."""

    root = Path.cwd().resolve()
    candidates = _discover(root, paths or config.paths, strict=bool(paths))
    if not candidates:
        raise LintInputError("No Markdown files matched the requested inputs.")
    diagnostics: list[Diagnostic] = []
    for source in candidates:
        try:
            display_path = source.relative_to(root).as_posix()
        except ValueError:
            display_path = source.as_posix()
        if any(fnmatch.fnmatch(display_path, pattern) for pattern in config.exclude):
            continue
        try:
            text = source.read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            raise LintInputError(f"Markdown must be UTF-8 encoded: {display_path}") from error
        except OSError as error:
            raise LintInputError(f"Could not read input {display_path}: {error}") from error
        diagnostics.extend(
            lint_text(text, display_path, root, config)
        )
    return sorted(
        diagnostics,
        key=lambda item: (item.path, item.line, item.column, item.rule_id),
    )


def _discover(
    root: Path,
    values: Sequence[str | Path],
    *,
    strict: bool,
) -> tuple[Path, ...]:
    found: set[Path] = set()
    for value in values:
        matched = False
        candidate = Path(value)
        resolved = candidate.resolve()
        if resolved.is_file():
            found.add(resolved)
            matched = True
            continue
        if resolved.is_dir():
            found.update(path.resolve() for path in resolved.rglob("*.md") if path.is_file())
            matched = True
            continue

        pattern = str(value)
        for match in glob.glob(pattern, root_dir=root, recursive=True):
            path = (root / match).resolve()
            if path.is_file():
                found.add(path)
                matched = True
        if strict and not matched:
            raise LintInputError(f"Input does not exist or matched no files: {value}")
    return tuple(sorted(found))
