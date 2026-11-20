# Week 5 quality submission — QR Attendance System

Everything for submission is in this folder. `QR_Attendance_Week5.zip` contains the same layout with `week5/` and `docs/week5/` directly at its root, ready to upload as one file. The unrelated grades/fees rubric filenames are retained so an assessor can locate the deliverables, but their examples use this project's real attendance rules and reporting service.

## Deliverable mapping

| Rubric | Included file | QR Attendance adaptation |
|---|---|---|
| 1. Kata and tests | week5/grades.py; week5/test_grades.py | Attendance percentage, rounding, N/A, invalid counts; extracted from the reporting formula |
| 2. Ruff/Pylint before | docs/week5/before.txt | Actual output on the preserved, portable pre-refactor service; versions/config included |
| 3. Findings, smells, hidden bug | docs/week5/findings.md | Actual diagnostics, N+1 queries, changing clock observations, deterministic bug reproduction |
| 4. Refactor and characterization | week5/fees.py; week5/test_fees.py | Refactored AttendanceReportService; same fixed-clock behavior as the real service |
| 5. Before/after and reflection | docs/week5/after.md | Measured results and an honest four-sentence pairing reflection |

Supporting files include the original service snapshot with SHA-256 provenance, an import-only portable baseline, the real schema, small clock/authorization helpers, deterministic SQLite fixtures, actual red/green evidence, quality configuration, and reproducible verification/ZIP tools. The application at the repository root and its uncommitted deployment edits are not modified by this exercise.

## Run tests

Python **3.11+** is sufficient for all code and tests; no Flask, running server, production database, or camera is needed. Open a terminal in this folder:

```sh
python -m unittest discover -s week5 -t . -v
```

Install the optional quality tools to reproduce the evidence:

```sh
python -m pip install -r requirements-quality.txt
python tools/capture_quality.py --phase all
python tools/verify_submission.py
python tools/build_submission.py
```

The preserved legacy module intentionally retains its findings and its observed bug. It is the `before` target; the final service is the `after` target. The clean-code Ruff check excludes the intentionally unchanged legacy/source snapshots. Identical configuration and 100-character limits are used for the two service measurements; only Pylint's `too-few-public-methods` is disabled for small value objects/protocols.

## What was refactored

`services/reporting_service.py` was copied from the current project into `docs/week5/source/reporting_service.py` without changing its bytes. `week5/legacy_fees.py` changes only its two helper imports so it can run independently. `week5/fees.py` preserves constructor/method names and result keys, extracts reusable count/percentage calculations, names the SQL, captures report time once, and aggregates the roster in one query.

The defect is real: the original course report calls the clock for each student. A session that reaches its deadline between students produces inconsistent denominators within one report. Fixed-clock characterization preserves the intended old behavior; separate regression tests document and fix the changing-clock case. See the detailed explanation in `docs/week5/findings.md`.

## Git, review and submission

The branch is `week5-quality`. Tests-first, implementation and documentation are recorded as separate actual commits. This is AI-assisted work; no human pair session or co-author identity is invented. `yasminwshoman` is the requested human reviewer. The repository originally has `master`; the requested `main` target is created from the existing remote baseline without changing application files or the default branch.

See `docs/week5/submission.md` for the verified PR/review state and `docs/week5/git-history.txt` for commit evidence. The user will submit the PR link or ZIP to the LMS personally; no LMS access or submission is requested from the assistant. A review request does not mean a review has already occurred.
