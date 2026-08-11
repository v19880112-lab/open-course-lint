# Open Course Lint Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build an offline Python 3.11+ linter and reusable GitHub Action that checks Markdown course lessons for learning objectives, practice, evidence, references, and valid local assets.

**Architecture:** Parse Markdown into tokens, identify configured pedagogical sections by heading aliases, and run independent structure and asset rules that return immutable diagnostics. A public runner API handles file discovery and exclusion; the CLI formats the same diagnostics for people, JSON consumers, and GitHub workflow annotations.

**Tech Stack:** Python 3.11+, markdown-it-py, PyYAML, pytest, Ruff, setuptools, composite GitHub Action.

## Global Constraints

- The core is offline and never uploads course content.
- Version 0.1 never rewrites course files, validates external URLs, or uses AI.
- Traditional Chinese and English headings work without configuration.
- Exit codes are 0 for success, 1 for lint errors, and 2 for configuration/runtime failures.
- External interviews, adoption, downloads, and repository installations must never be fabricated.

## Delivery Tasks

1. Define public models and configuration loading with test-first coverage.
2. Parse lesson sections and Markdown links without matching fenced code examples.
3. Implement structure and local-asset rules as independent diagnostic producers.
4. Implement path discovery, exclusion, severity overrides, and the public `lint_paths` API.
5. Implement text, JSON, and GitHub annotation output plus the three CLI exit states.
6. Package the composite GitHub Action, valid/invalid examples, bilingual documentation, and community files.
7. Run unit, integration, lint, package-build, install, and example verification before handoff.

