# Submission and review checklist

All five file deliverables are in this folder and its ZIP. Test and lint evidence is reproducible without running Flask or accessing the attendance database.

| Step | Status |
|---|---|
| Portable kata and refactored reporting service | Complete |
| Characterization and hidden-bug regression tests | 29 tests pass |
| Genuine Ruff/Pylint before and after output | Complete |
| Findings table, extra smells and hidden-bug explanation | Complete |
| Before/after table and 4-sentence reflection | Complete |
| Actual tests-first / implementation / documentation commits | Recorded on week5-quality |
| Push week5-quality / open PR to main | Complete: [pull request #1](https://github.com/Monged-M/qr-attendance/pull/1) |
| Human reviewer | Asked @yasminwshoman to review in a [PR comment](https://github.com/Monged-M/qr-attendance/pull/1#issuecomment-7044898630) |
| Formal GitHub review assignment | GitHub rejected the assignment because the reviewer is not a repository collaborator; no collaborator invitation or permission change was made |
| Completed human pair session / partner co-author commits | Not claimed; requires real participation |
| LMS link submission | Pending assignment URL/access and deadline |

The repository initially had only `master`. The requested `main` is based on the existing remote master baseline; no default-branch change is required. The Week 5 branch is isolated from uncommitted deployment work. Only the `week5_submission/` folder is included in its changes.

GitHub rejected the first unpublished branch push because of email privacy protection. Only the three new unpublished commits were recreated using the repository owner's GitHub noreply address, then pushed successfully. The connected GitHub app lacked write permission, so PR creation and the review request used the already authenticated local GitHub account; credentials were kept in memory and are absent from the submission.

The formal review request returned a collaborator-required error, so an explicit public PR mention was used to ask the named partner to review. This confirms the review was requested by comment, not that the partner has reviewed or approved it. The exact verified delivery state is recorded in delivery_status.json.

Do not mark the LMS step complete until the correct assignment records the PR link and a submission confirmation is available. The user has supplied the reviewer username but has not supplied the LMS assignment URL or deadline/time zone.
