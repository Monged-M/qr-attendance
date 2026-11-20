# Findings — QR Attendance reporting

## Scope and provenance

This is the project's `AttendanceReportService`, adapted to the assignment's `fees.py` filename. The original bytes are preserved in `source/reporting_service.py`; `source/provenance.json` records their SHA-256 and original local Git HEAD. `week5/legacy_fees.py` changes only two imports to portable helpers; business logic is unchanged. No fee calculation or unrelated grading example is represented as a production attendance feature.

## Tool findings

Actual commands, output, versions and exit codes are recorded in before.txt, after.txt, tool_versions.txt and the metrics JSON files. Both runs use the supplied pyproject.toml and the same 100-character line limit.

| Finding | Baseline location | Evidence | Why it matters | Change |
|---|---|---|---|---|
| Unsorted/unformatted imports | legacy_fees.py:2 | Ruff I001 | Makes dependencies harder to scan | Grouped imports; clear dependency on shared percentage function |
| Overlong statements | legacy_fees.py:22,24,35,36 | 4 Ruff E501; 3 Pylint C0301 | Eligibility, parameters and query construction are difficult to review | Named multiline SQL constants and readable calls |
| Missing class documentation | legacy_fees.py:6 | Pylint C0115 | Report responsibilities are implicit | Added concise service contract |
| Missing public method documentation | legacy_fees.py:10,26,33 | 3 Pylint C0116 | Completion/enrollment/N/A behavior is hard to discover | Documented methods and shared count summarizer |

Ruff and Pylint count different constructs, so their totals are reported separately; a shared overlong line is not two independent business defects. The final reporting service has zero findings under both configured tools. A high lint score alone does not establish correct attendance rules.

## Extra smells identified by inspection

| Smell | Evidence in the actual service | Consequence | Resolution or scope |
|---|---|---|---|
| N+1 report queries | course_report lists N students, then calls student_summary/student_history N times | Database round-trips grow with roster size | One aggregate query; assigned-instructor authorization still uses two queries |
| Multiple observations of mutable time | student_history invokes timestamp each time it is called from a course report | A deadline can be crossed partway through one report | Capture observed_at once per public report |
| SQL and control flow mixed in long expressions | Conditional course filter concatenated into a long execute call | Hard to audit parameter order and eligibility | Named SQL, isolated _history_at helper, parameterized filters |
| Repeated report-summary responsibility | Counts, missing sessions and percentage are assembled inline | Easy to diverge when adding aggregate reporting | summarize_counts plus the attendance_percentage kata function |
| Primitive representation of UTC microseconds | The unit is implicit in integer columns and comparisons | Unit mistakes could corrupt boundary handling | Named fixture instants and explicit conversion helper; production schema preserved |
| User-level tests alone miss batch consistency | Original tests check one student's percentages with a fixed clock | Every individual assertion can pass while the course report is inconsistent | SequenceClock regression and a shared fixed-clock characterization contract |

## Hidden bug: one report can have two denominators

The original code follows `course_report -> student_summary -> student_history -> timestamp(clock)` for each student. Consider two students enrolled at the same instant for the same course and an active session with deadline D. The first clock observation returns D minus one microsecond; the second returns exactly D. The first student's report excludes the session, while the second student's report includes it, even though both rows belong to one report with the same eligibility.

In the fixture, Alice and Bob were both enrolled at session start. A third student enrolled one microsecond late, so that student's earlier session must always be excluded:

| Report version | Clock observations | Eligible totals for Alice, Bob, late student |
|---|---:|---|
| Legacy at successive D−1µs, D, D | 3 | [0, 1, 0] |
| Refactored with one captured D−1µs | 1 | [0, 0, 0] |
| Either implementation under a fixed clock at D | Legacy 3 / final 1 | [1, 1, 0] |

The specification treats exactly D as completed. The correction does not add a grace period: it evaluates the entire report at the one captured instant. A single aggregate SELECT also keeps the course summary within one SQLite statement snapshot. Separate per-student calls still represent separate reports and may legitimately observe different times.

`HiddenBugTests.test_legacy_can_use_different_denominators_in_one_report` documents the observed defect and passes only when the legacy behavior is reproduced. `test_refactored_report_captures_time_once` requires the corrected batch semantics; it failed against the original alias before implementation. The query-growth regression also failed in the red phase (6 SELECTs instead of 3). These genuine failures are preserved in tdd-red.txt; the kata was also unimplemented during that run.

## Characterization versus intentional change

Eleven shared characterization cases run against both implementations: N/A, active exclusion, exact deadline, explicit early close, enrollment timing, history row shape/filter/order, alphabetical roster, permissions, manual absence, empty roster, and multi-session percentages. Both versions must preserve these fixed-clock results. The clock-consistency fix is a deliberate correction beyond behavior-preserving cleanup and is tested separately, rather than silently changing the characterized contract.

## Measurement references

Rules and commands were checked against the official [Ruff linter documentation](https://docs.astral.sh/ruff/linter/) and [Pylint running guide](https://pylint.pycqa.org/en/stable/user_guide/usage/run.html). Actual installed versions and local captured output, rather than documentation example scores, are the evidence for this submission.
