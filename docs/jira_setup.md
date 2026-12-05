# Jira setup (15+ stories, sprint goals, burndown)

The backlog is in [product_backlog.md](product_backlog.md) and [jira_import.csv](jira_import.csv) (17 stories with Given-When-Then in the description).

## Steps
1. Create a Jira Software project (Scrum template), name "QR Attendance".
2. Create 4 epics: *E1 Accounts and access*, *E2 Courses and enrollment*, *E3 QR attendance*, *E4 Reports and corrections*. Optional label "Enabler" for US-13/14, "Stretch" for ST-01..03.
3. Import `jira_import.csv` (Settings > System > External System Import > CSV). Map Summary, Issue Type, Description, Priority, Labels, Story point estimate, and Epic link/Parent. Check that all 17 issues arrived.
4. Create Sprints 1-5 and set one-line goals (see [roles_and_rotation.md](roles_and_rotation.md)). Put US-01..03 in Sprint 1, US-04..05 in 2, US-06..09 in 3, US-10..11 in 4, US-12..13 in 5 as in the backlog.
5. Move issues through the board as the work actually completes. **Closing a sprint in Jira with real dates is what produces a real burndown and velocity chart** (Reports > Burndown Chart, Velocity Chart). If sprints were already finished before the board existed, say so honestly at the demo; do not fabricate history.
6. Link the Jira board URL in the evaluation form (Form Details sheet) and the README.
7. Each Jira issue key should appear in branch names and PR titles (e.g. `US-14-docker`), so commits and tickets connect.

## Definition of Done
Add [definition_of_done.md](definition_of_done.md) to the board (Confluence page or pinned link) and apply it at review.
