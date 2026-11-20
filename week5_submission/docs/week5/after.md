# Before and after — QR Attendance reporting

| Measure | Before: legacy_fees.py | After: fees.py |
|---|---|---|
| Ruff findings (same rules/config) | 5 | 0 |
| Pylint findings (same rules/config) | 7 | 0 |
| Pylint score | 6.67/10 | 10.00/10 |
| Instructor course-report SELECTs for N enrolled students | N + 3 | 3 |
| SELECTs for 3-student fixture | 6 | 3 |
| Clock observations for N-student course report | N | 1 |
| Crossing-deadline eligible totals | [0, 1, 0] | [0, 0, 0] at the single captured instant |
| Existing fixed-clock characterization | Preserved baseline | Same 11 cases pass |
| Summary calculation | Inline in student_summary | Shared summarize_counts / attendance_percentage |
| SQL readability | Embedded, long expressions | Named SQL and an isolated history helper |
| Verification suite | Actual red: 2 regression failures plus unimplemented kata errors | 29 tests pass, including 22 characterization runs |

before.txt and after.txt are raw captured service-tool output. verification.txt includes tests, Ruff checks on all new code/tools, and Pylint checks on the final core modules. The legacy module and original snapshot remain intentionally unchanged for comparison. No wall-clock speedup or whole-application lint score is claimed.

## Pairing reflection — four sentences

This exercise was prepared with AI assistance, and no completed two-person pairing session is claimed. Writing shared characterization tests before the refactor made enrollment timing, N/A percentages and exact-deadline behavior explicit. The clock-sequence regression exposed a correctness defect that lint tools did not detect, while the query-count test made the N+1 improvement measurable. The requested human reviewer is yasminwshoman, who can challenge the SQL and boundary tests before the work is merged.
