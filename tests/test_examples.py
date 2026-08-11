from pathlib import Path

from course_lint.cli import main

ROOT = Path(__file__).parent.parent


def test_valid_example_passes(monkeypatch) -> None:
    monkeypatch.chdir(ROOT)

    assert main(["examples/valid-course"]) == 0


def test_invalid_example_matches_documented_report(monkeypatch, capsys) -> None:
    monkeypatch.chdir(ROOT)

    assert main(["examples/invalid-course"]) == 1
    expected = (ROOT / "examples/invalid-course/expected-report.txt").read_text(
        encoding="utf-8"
    )
    assert capsys.readouterr().out == expected
