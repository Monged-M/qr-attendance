# AI usage log

Honest record of where AI assistants were used and how the output was checked. Written to be read in the individual discussion (question 11). Each member should be able to explain every entry that touches their own code.

## 1. Initial build (5 Nov 2026, phases 0-5)
- What: the Flask application, tests and documents in the first six commits.
- Evidence of AI use: README and sprint reports refer to "the pasted brief" and a request to implement all sprints; the commit history is a single author on a single day.
- Tool / who ran it / prompts kept: **[team to fill in]**
- How it was checked: 40 unittest cases (fake clock for QR and deadline boundaries, concurrency test), a documented browser smoke test (`tools/browser_smoke.py`). Physical camera on a real phone was not exercised at that time.
- Known gap: **[team to fill in]** whether each member has read and can explain the code they present.

## 2. Gap-closing session (5 Dec 2026, Claude)
What the assistant produced, in this repository:
- `docs/user_stories.md`, `product_backlog.md`, `jira_import.csv`: rewrote 13 stories as Given-When-Then and added US-14 (deployment) and ST-01..03 (3 stretch stories already in the backlog), 4 epics.
- `Dockerfile`, `.dockerignore`, `wsgi.py`, `.github/workflows/ci.yml`, `pyproject.toml` (ruff, coverage gate), `requirements-dev.txt`, gunicorn added to `requirements.txt`.
- `features/` (9 Gherkin scenarios, 11 runs with outlines) reusing `tests/attendance_base.py`.
- Lint fixes: 5 unused imports removed (`routes/auth.py`, `routes/helpers.py`, `services/qr_service.py`, `tests/test_integration.py`, `tests/test_setup.py`).
- Templates for DoD, roles, retro, user feedback, demo script, deployment, and the report text.

How it was verified (and the limits):
- `python -m unittest discover`: 40 tests passed after the lint fixes. The sandbox had no `qrcode` package and no network, so a throwaway stub of `qrcode` was used for that run; the real `qrcode==8.2` is in `requirements.txt` and CI uses it. Re-run on your machine.
- `ruff check .` passes with the settings in `pyproject.toml` (E501 line-length is ignored; existing code was not reformatted).
- Gherkin: the sandbox had no `behave` either, so the scenarios were run with a small stand-in runner that loads the same step files. They passed. Real `behave features` is a CI step and must be run once by the team.
- Not done / not verified: Docker image was not built, CI has not run, coverage was not re-measured (88% was measured earlier by the previous review), nothing was deployed, no user was tested.
- Not generated on purpose: user feedback, retro content, Scrum role rotation, peer evaluation, commit history for other members. These must come from the team.

## 3. Rules the team follows
- AI output is read before it is committed; the author of a PR must be able to explain it.
- Nothing generated is presented as evidence of something that did not happen (feedback, retro, roles).
- Entries below: add one per significant use (date, member, tool, task, what we changed, how we checked).

| Date | Member | Tool | Task | What we changed | How we verified |
|---|---|---|---|---|---|
| | | | | | |
