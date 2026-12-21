#!/usr/bin/env python3

"""Run every pytest test script in this directory."""

import sys
from pathlib import Path

import pytest


def main() -> int:
    """Collect and run all test_*.py scripts directly under tests/."""
    tests_dir = Path(__file__).resolve().parent
    project_root = tests_dir.parent
    source_dir = project_root / "src"
    if source_dir.is_dir():
        sys.path.insert(0, str(source_dir))
    test_scripts = sorted(tests_dir.glob("test_*.py"))
    if not test_scripts:
        print(f"No test_*.py scripts found in {tests_dir}")
        return pytest.ExitCode.NO_TESTS_COLLECTED

    return pytest.main(["-v", *(str(path) for path in test_scripts)])


if __name__ == "__main__":
    raise SystemExit(main())
