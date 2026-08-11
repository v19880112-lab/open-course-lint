from __future__ import annotations

from pathlib import Path
from urllib.parse import unquote, urlsplit

from .config import Config
from .models import Diagnostic, Severity
from .parser import parse_references, parse_sections

MISSING_RULES = {
    "objectives": ("OCL001", "Missing learning objectives section."),
    "practice": ("OCL002", "Missing practice section."),
    "evidence": ("OCL003", "Missing evidence section."),
    "references": ("OCL005", "Missing references section."),
}

SECTION_LABELS = {
    "objectives": "Learning objectives",
    "practice": "Practice",
    "evidence": "Evidence",
}


def lint_text(
    text: str,
    path: str,
    base_dir: Path,
    config: Config,
) -> list[Diagnostic]:
    """Lint one Markdown document without reading or writing external content."""

    tokens, sections = parse_sections(text, config.heading_aliases)
    diagnostics: list[Diagnostic] = []

    for kind in ("objectives", "practice", "evidence", "references"):
        if kind in sections:
            continue
        rule_id, message = MISSING_RULES[kind]
        severity = config.severity_for(rule_id)
        if severity is not None:
            diagnostics.append(_diagnostic(rule_id, severity, message, path, 1))

    empty_severity = config.severity_for("OCL004")
    if empty_severity is not None:
        for kind in ("objectives", "practice", "evidence"):
            section = sections.get(kind)
            if section is not None and not _has_content(section.body):
                diagnostics.append(
                    _diagnostic(
                        "OCL004",
                        empty_severity,
                        f"{SECTION_LABELS[kind]} section is empty.",
                        path,
                        section.line,
                    )
                )

    list_severity = config.severity_for("OCL008")
    if list_severity is not None:
        for kind in ("objectives", "practice", "evidence"):
            section = sections.get(kind)
            if section is None or not _has_content(section.body) or _has_list(section.body):
                continue
            diagnostics.append(
                _diagnostic(
                    "OCL008",
                    list_severity,
                    f"{SECTION_LABELS[kind]} section should use a list.",
                    path,
                    section.line,
                )
            )

    missing_asset_severity = config.severity_for("OCL006")
    missing_alt_severity = config.severity_for("OCL007")
    source_dir = (base_dir / Path(path).parent).resolve()
    for reference in parse_references(tokens):
        if missing_asset_severity is not None and _is_local_relative(reference.target):
            target = _local_target(reference.target)
            if target and not (source_dir / target).exists():
                diagnostics.append(
                    _diagnostic(
                        "OCL006",
                        missing_asset_severity,
                        f"Local target does not exist: {reference.target}",
                        path,
                        reference.line,
                    )
                )
        if (
            missing_alt_severity is not None
            and reference.is_image
            and not (reference.alt_text or "").strip()
        ):
            diagnostics.append(
                _diagnostic(
                    "OCL007",
                    missing_alt_severity,
                    "Image is missing alternative text.",
                    path,
                    reference.line,
                )
            )

    return sorted(diagnostics, key=lambda item: (item.line, item.column, item.rule_id))


def _has_content(tokens: tuple[object, ...]) -> bool:
    return any(
        bool(getattr(token, "content", "").strip())
        for token in tokens
        if getattr(token, "type", "") in {"inline", "fence", "code_block"}
    )


def _has_list(tokens: tuple[object, ...]) -> bool:
    return any(
        getattr(token, "type", "") in {"bullet_list_open", "ordered_list_open"}
        for token in tokens
    )


def _is_local_relative(target: str) -> bool:
    parsed = urlsplit(target)
    return bool(target) and not parsed.scheme and not target.startswith(("#", "/", "//"))


def _local_target(target: str) -> str:
    return unquote(urlsplit(target).path)


def _diagnostic(
    rule_id: str,
    severity: Severity,
    message: str,
    path: str,
    line: int,
    column: int = 1,
) -> Diagnostic:
    return Diagnostic(rule_id, severity, message, path, line, column)
