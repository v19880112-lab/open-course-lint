# Contributing

Thank you for improving open course maintenance. Please open an issue with a minimal Markdown example before proposing a new rule.

Set up Python 3.11+ and run:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/pytest
.venv/bin/ruff check .
```

Add a failing behavior test first. Keep rules deterministic, offline, bilingual where relevant, and backward compatible with the documented `Diagnostic` fields. Do not add telemetry, content uploads, external URL requests, or mandatory AI calls.
