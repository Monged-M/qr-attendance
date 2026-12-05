# 10-minute demo script

Rehearse with a timer. Every member speaks. Use the **deployed URL**, a real phone for the camera, and have the unit test run and the CI page open in other tabs.

| Time | Segment | Speaker | What to show |
|---|---|---|---|
| 0:00-1:00 | Problem, idea, key rule | [name] | Paper registers vs signed 30 s QR + 10 min window |
| 1:00-2:30 | Admin: course + enrollment (E1, E2) | [name] | Create course, assign instructor, enroll student |
| 2:30-5:00 | Instructor starts session; student scans on phone (E3) | [name], [name] | Live count updates; repeat scan rejected; old code rejected after 30 s |
| 5:00-6:00 | Boundary rule | [name] | Gherkin outline 29/30 and 599/600 passing (or `python -m unittest tests.test_qr_tokens`) |
| 6:00-7:00 | Reports and audited correction (E4) | [name] | Correct a record with reason; audit row; new percentage |
| 7:00-8:00 | Engineering | [name] | PR with review, branch protection, CI green (lint, tests, 80% coverage, Docker), tag v1.0 |
| 8:00-9:00 | Agile | [name] | Jira board, sprint goals, burndown/velocity, DoD, role rotation at Sprint 3 |
| 9:00-10:00 | User feedback + what changed | [name] | Findings and the stories delivered in Sprint 4 |

Pre-flight checklist: app up, no seeded demo accounts, phone logged in as a student, test course exists, two browser profiles ready, Wi-Fi tested, token fallback known if camera fails.
If something breaks: say what it is, show the test that covers it, move on; never refresh blindly.

Individual questions to prepare: each member picks one delivered story, walks through the code path, and points to its test.
