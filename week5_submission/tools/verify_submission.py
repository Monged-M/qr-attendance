"""Verify the complete portable submission and record real evidence."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    """Check tests, all authored code with Ruff, and core modules with Pylint."""
    modules = [
        "week5/grades.py",
        "week5/test_grades.py",
        "week5/fees.py",
        "week5/test_fees.py",
        "week5/fixtures.py",
        "week5/project_context.py",
        "tools/capture_quality.py",
        "tools/verify_submission.py",
        "tools/build_submission.py",
    ]
    commands = [
        ["unittest", "discover", "-s", "week5", "-t", ".", "-v"],
        ["ruff", "check", "--config", "pyproject.toml", *modules],
        [
            "pylint",
            "--rcfile=pyproject.toml",
            "--reports=n",
            "week5/grades.py",
            "week5/fees.py",
            "week5/project_context.py",
        ],
    ]
    blocks = []
    for arguments in commands:
        result = subprocess.run(
            [sys.executable, "-m", *arguments],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        output = result.stdout + result.stderr
        blocks.append(
            f"$ python -m {' '.join(arguments)}\n{output}\nExit code: {result.returncode}"
        )
        if result.returncode:
            print(output)
            raise SystemExit(result.returncode)
    (ROOT / "docs/week5/verification.txt").write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    print("PASS: unittest suite, Ruff on authored modules/tools, Pylint on core modules.")


if __name__ == "__main__":
    main()
