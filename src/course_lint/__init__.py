"""Public API for Open Course Lint."""

from .models import Diagnostic, Severity
from .runner import lint_paths

__all__ = ["Diagnostic", "Severity", "lint_paths"]
