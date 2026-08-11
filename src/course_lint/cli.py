from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from .config import ConfigError, load_config
from .formatters import format_diagnostics
from .models import Severity
from .runner import LintInputError, lint_paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="course-lint",
        description="Lint learning outcomes and local assets in Markdown courses.",
    )
    parser.add_argument("paths", nargs="*", help="Markdown files, directories, or globs")
    parser.add_argument("--config", type=Path, help="configuration YAML path")
    parser.add_argument(
        "--format",
        choices=("text", "json", "github"),
        default="text",
        dest="output_format",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config_path = args.config
    if config_path is None and Path("course-lint.yml").is_file():
        config_path = Path("course-lint.yml")
    try:
        config = load_config(config_path)
        diagnostics = lint_paths(args.paths, config)
    except (ConfigError, LintInputError) as error:
        print(f"course-lint: error: {error}", file=sys.stderr)
        return 2

    output = format_diagnostics(diagnostics, args.output_format)
    if output:
        print(output)
    return 1 if any(item.severity is Severity.ERROR for item in diagnostics) else 0


if __name__ == "__main__":
    raise SystemExit(main())
