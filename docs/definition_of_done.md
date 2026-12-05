# Definition of Done

A story is **Done** only when every item below is true. The Scrum Master checks the list at the sprint review; a story that misses an item goes back to *In Progress*, it is not split into "done but..." states.

## Story level
1. Every Given-When-Then scenario in [user_stories.md](user_stories.md) for the story is covered by an automated test (unit or integration) or a Gherkin scenario in `features/`.
2. New code has tests; `coverage report --fail-under=80` still passes.
3. `ruff check .` is clean.
4. The change reached `master` through a pull request, reviewed and approved by at least one other member, with CI green.
5. The feature works end to end in a browser (manual check by someone other than the author) and, from Sprint 5 on, on the deployed URL.
6. No secrets, local databases, or demo passwords are committed.
7. Backlog status, sprint report, and relevant docs (README, testing.md) are updated in the same PR.

## Sprint level
8. Increment is runnable from a clean checkout using the README.
9. Sprint report lists stories finished, verification performed, known issues.
10. Retrospective held; action items recorded in `docs/retro_sprint*.md` and turned into tickets.

## Release level (v1.0)
11. CI green on `master`; Docker image builds and runs.
12. Deployed over HTTPS with a strong `SECRET_KEY` and `COOKIE_SECURE=1`; no seeded demo accounts.
13. Tag `v1.0` created after the final deployment check.
