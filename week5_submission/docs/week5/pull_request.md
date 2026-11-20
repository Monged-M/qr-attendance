# Week 5: characterize and refactor QR attendance reporting

The course attendance report reads the clock separately for each student, allowing a session deadline crossed during generation to produce inconsistent eligible-session totals within one report. This self-contained Week 5 exercise preserves the original reporting service, characterizes its fixed-clock behavior, captures one report instant, and replaces N per-student history queries with one aggregate query.

All deliverables are under `week5_submission/`, with rubric-compatible code paths in `week5/` and documents in `docs/week5/` inside that folder. The attendance-percentage kata uses the rubric's grades.py name; the reporting refactor uses fees.py. The running application's files and the unrelated deployment work are excluded from this PR.

Validation: 29 unittest tests pass; the reporting service goes from 5 Ruff / 7 Pylint findings (6.67/10) to zero findings (10.00/10) with unchanged lint settings. Eleven shared characterization cases run against both legacy and refactored services. Separate tests reproduce the changing-clock bug, fix it, and verify query count stays constant as the roster grows.

Review focus for @yasminwshoman: verify exact deadline handling, late-enrollment denominators, N/A and implicit absence, ownership checks, and the aggregate SQL. The pairing reflection explicitly identifies AI assistance and does not claim an unobserved human pairing session. The user will submit to the LMS personally; this delivery covers GitHub and the portable submission package.
