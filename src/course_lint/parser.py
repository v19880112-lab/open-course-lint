from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from markdown_it import MarkdownIt
from markdown_it.token import Token


@dataclass(frozen=True, slots=True)
class Section:
    kind: str
    line: int
    level: int
    body: tuple[Token, ...]


@dataclass(frozen=True, slots=True)
class MarkdownReference:
    target: str
    line: int
    is_image: bool
    alt_text: str | None


def parse_sections(
    text: str,
    heading_aliases: Mapping[str, tuple[str, ...]],
) -> tuple[tuple[Token, ...], dict[str, Section]]:
    """Parse configured pedagogical sections from Markdown tokens."""

    tokens = tuple(MarkdownIt("commonmark").parse(text))
    aliases = {
        alias.strip().casefold(): kind
        for kind, values in heading_aliases.items()
        for alias in values
    }
    found: dict[str, Section] = {}

    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token.type != "heading_open" or index + 1 >= len(tokens):
            index += 1
            continue

        title_token = tokens[index + 1]
        kind = aliases.get(title_token.content.strip().casefold())
        if kind is None:
            index += 1
            continue

        level = int(token.tag[1:])
        end = index + 3
        while end < len(tokens):
            candidate = tokens[end]
            if candidate.type == "heading_open" and int(candidate.tag[1:]) <= level:
                break
            end += 1

        line = token.map[0] + 1 if token.map else 1
        found.setdefault(kind, Section(kind, line, level, tokens[index + 3 : end]))
        index = end

    return tokens, found


def parse_references(tokens: tuple[Token, ...]) -> tuple[MarkdownReference, ...]:
    """Return links and images from parsed inline content."""

    references: list[MarkdownReference] = []
    for token in tokens:
        if token.type != "inline" or not token.children:
            continue
        line = token.map[0] + 1 if token.map else 1
        for child in token.children:
            if child.type == "image":
                references.append(
                    MarkdownReference(child.attrGet("src") or "", line, True, child.content)
                )
            elif child.type == "link_open":
                references.append(
                    MarkdownReference(child.attrGet("href") or "", line, False, None)
                )
    return tuple(references)
