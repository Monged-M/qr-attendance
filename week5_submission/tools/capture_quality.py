"""Capture actual tool output; never synthesize scores or diagnostic counts."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = ROOT / "docs" / "week5"


def run(arguments):
    """Run a pinned Python tool in the standalone submission directory."""
    environment = {**os.environ, "PYTHONIOENCODING": "utf-8", "NO_COLOR": "1"}
    result = subprocess.run(
        [sys.executable, "-m", *arguments],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        env=environment,
    )
    return result.returncode, result.stdout + result.stderr


def capture(phase):
    """Write evidence for the preserved baseline or final reporting service."""
    target = "week5/legacy_fees.py" if phase == "before" else "week5/fees.py"
    commands = [
        ["ruff", "check", "--config", "pyproject.toml", "--output-format", "concise", target],
        ["pylint", "--rcfile=pyproject.toml", "--reports=n", "--score=y", target],
    ]
    blocks = [f"QR Attendance Week 5: actual {phase} refactoring output\n"]
    for arguments in commands:
        status, output = run(arguments)
        blocks.append(f"$ python -m {' '.join(arguments)}\n{output}\nExit code: {status}\n")
    DOCUMENTS.mkdir(parents=True, exist_ok=True)
    (DOCUMENTS / f"{phase}.txt").write_text("\n".join(blocks), encoding="utf-8")
    ruff_status, ruff_json = run(
        [
            "ruff",
            "check",
            "--config",
            "pyproject.toml",
            "--output-format",
            "json",
            target,
        ]
    )
    pylint_status, pylint_json = run(
        [
            "pylint",
            "--rcfile=pyproject.toml",
            "--reports=n",
            "--output-format=json2",
            target,
        ]
    )
    ruff_messages = json.loads(ruff_json)
    pylint_result = json.loads(pylint_json)
    metrics = {
        "target": target,
        "ruff_count": len(ruff_messages),
        "pylint_count": len(pylint_result["messages"]),
        "pylint_score": pylint_result["statistics"]["score"],
        "ruff_exit_code": ruff_status,
        "pylint_exit_code": pylint_status,
    }
    (DOCUMENTS / f"{phase}_metrics.json").write_text(
        json.dumps(metrics, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(metrics))


def main():
    """Select the evidence phase explicitly to preserve the original red run."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=["before", "after", "all"], default="all")
    arguments = parser.parse_args()
    phases = ("before", "after") if arguments.phase == "all" else (arguments.phase,)
    for phase in phases:
        capture(phase)
    versions = []
    for module in ("ruff", "pylint"):
        _, output = run([module, "--version"])
        versions.append(output.strip())
    versions.append(sys.version)
    (DOCUMENTS / "tool_versions.txt").write_text("\n".join(versions) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
