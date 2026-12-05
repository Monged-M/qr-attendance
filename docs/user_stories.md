# User stories and acceptance criteria

17 stories in 4 MVP epics plus enablers. Every criterion is Given-When-Then. Each story is written to be INVEST:
**I**ndependent enough to schedule alone, **N**egotiable in detail, **V**aluable to a named role, **E**stimable (points in
[product_backlog.md](product_backlog.md)), **S**mall enough for one sprint, **T**estable (test names in [testing.md](testing.md),
Gherkin in `features/`).

| Epic | Name | Stories | Sprint |
|---|---|---|---|
| E1 | Accounts and access | US-01, US-02, US-03 | 1 |
| E2 | Courses and enrollment | US-04, US-05 | 2 |
| E3 | QR attendance | US-06, US-07, US-08, US-09, US-12 | 3 (US-12 in 5) |
| E4 | Reports and corrections | US-10, US-11 | 4 |
| Enablers | Delivery, quality, deployment | US-13, US-14 | 5 |
| Stretch (Could Have) | Not in MVP | ST-01, ST-02, ST-03 | unassigned |

---

## E1 — Accounts and access

### US-01 Student registration
**As a** student **I want** to register with my university email and student number **so that** I can check in to my courses.

- **Scenario: valid registration** — *Given* I am not signed in, *When* I submit a name, a unique valid email, a unique student number and matching passwords of 8+ characters, *Then* a student account is created, the password is stored only as a hash, and I can sign in.
- **Scenario: duplicate identity** — *Given* an account already uses my email or student number, *When* I submit the form, *Then* registration is rejected with a clear message and no second account exists.
- **Scenario: role injection** — *Given* I am on the public form, *When* I tamper the request to include `role=admin`, *Then* the account is still created as a student.

### US-02 Sign in, sign out, CSRF
**As a** registered user **I want** to sign in and out **so that** my attendance data stays private.

- **Scenario: valid sign-in** — *Given* I have an account, *When* I submit the correct email and password, *Then* a fresh session starts and I land on my role dashboard.
- **Scenario: invalid sign-in** — *Given* I have an account, *When* I submit a wrong password, *Then* I stay signed out and see a generic error.
- **Scenario: protected pages** — *Given* I am signed out, *When* I open any dashboard URL, *Then* I am redirected to sign in.
- **Scenario: CSRF** — *Given* I am signed in, *When* a POST arrives without a valid CSRF token, *Then* it is rejected and nothing changes.
- **Scenario: sign-out** — *Given* I am signed in, *When* I POST sign-out, *Then* my session is cleared.

### US-03 Controlled user provisioning
**As an** administrator **I want** to create staff accounts and manage roles **so that** privileges are never self-granted.

- **Scenario: staff creation** — *Given* I have shell access, *When* I run `create-user --role instructor`, *Then* the account exists with a hashed password.
- **Scenario: role change** — *Given* a user with no course relationships, *When* I change their role, *Then* it is saved.
- **Scenario: guarded change** — *Given* a user who is enrolled, assigned, or the last administrator, *When* I try to change their role, *Then* the change is refused.

## E2 — Courses and enrollment

### US-04 Courses and instructor assignment
**As an** administrator **I want** to create courses and assign instructors **so that** teaching is organized.

- **Scenario: create course** — *Given* I am an administrator, *When* I submit a code, name, semester and an instructor, *Then* the course exists and that instructor can open it.
- **Scenario: duplicate code** — *Given* course CS101 exists in Fall 2026, *When* I create CS101 in Fall 2026 again, *Then* it is rejected; the same code in another semester is accepted.
- **Scenario: unrelated instructor** — *Given* an instructor not assigned to the course, *When* they open it, *Then* access is denied.

### US-05 Enrollment and rosters
**As an** administrator **I want** to enroll students in courses **so that** only eligible students can check in.

- **Scenario: enroll** — *Given* a course and a registered student, *When* I enroll the student, *Then* the roster shows them with an enrollment timestamp.
- **Scenario: duplicate or wrong role** — *Given* a student is already enrolled or the user is not a student, *When* I enroll them, *Then* it is rejected.
- **Scenario: roster privacy** — *Given* a student not enrolled in the course, *When* they open it, *Then* access is denied.

## E3 — QR attendance

### US-06 Ten-minute sessions
**As an** instructor **I want** to start and close an attendance session **so that** check-in is limited to a ten-minute window.

- **Scenario: start** — *Given* I am assigned to the course, *When* I start a session, *Then* it lasts exactly 600 seconds and only one session is active.
- **Scenario: deadline** — *Given* a session started at T, *When* a student checks in at T+599 s, *Then* it succeeds; *When* at T+600 s, *Then* it is rejected.
- **Scenario: early close** — *Given* an active session, *When* I close it, *Then* further check-ins fail immediately.

### US-07 Rotating signed QR code
**As an** instructor **I want** a QR code that changes every 30 seconds **so that** old codes cannot be reused.

- **Scenario: current code** — *Given* a session started at T, *When* a code issued at T is scanned at T+29 s, *Then* it is accepted.
- **Scenario: rotation** — *Given* the same code, *When* it is scanned at T+30 s, *Then* it is rejected as expired and a new code is displayed.
- **Scenario: tampering** — *Given* a token whose payload or signature was altered, *When* it is submitted, *Then* it is rejected as invalid.

### US-08 Scan and check in
**As a** student **I want** to scan the QR code with my phone **so that** my attendance is recorded.

- **Scenario: success** — *Given* I am enrolled and the session is open, *When* I submit a valid token, *Then* I see "Attendance marked successfully." and one record exists for me.
- **Scenario: duplicate** — *Given* I already checked in, *When* I submit again, *Then* I see "Already marked present." and no second record is created, even for concurrent requests.
- **Scenario: ineligible** — *Given* I am not enrolled, or the session is closed, late, or the code is expired, *When* I submit, *Then* the check-in is rejected.
- **Scenario: identity** — *Given* my request contains another student's ID, *When* it is processed, *Then* the record belongs to the signed-in account.
- **Scenario: no camera** — *Given* my camera is unavailable or the page is not HTTPS, *When* I open Scan, *Then* I see an explanation and a paste-token fallback.

### US-09 Live participation
**As an** instructor **I want** to see who has checked in as it happens **so that** I can monitor the class.

- **Scenario: live count** — *Given* an active session, *When* a student checks in, *Then* the present/eligible count and roster update within a few seconds.
- **Scenario: end** — *Given* the session is closed or past its deadline, *When* the page polls, *Then* no QR is issued.

### US-12 Responsive pages
**As a** student on a phone **I want** pages that fit my screen **so that** I can scan during class.

- **Scenario: mobile layout** — *Given* a 375 px wide screen, *When* I open the dashboard and scan pages, *Then* nothing overflows horizontally and forms are usable.
- **Scenario: accessibility** — *Given* any form, *When* I use a screen reader, *Then* every input has a label.

## E4 — Reports and corrections

### US-10 Reports and history
**As a** student or instructor **I want** attendance percentages and history **so that** I can track attendance.

- **Scenario: eligible sessions only** — *Given* a student enrolled after a session started, *When* the report is calculated, *Then* that session is excluded for them.
- **Scenario: absence is implicit** — *Given* a completed session with no record for a student, *When* the report is calculated, *Then* it counts as absent.
- **Scenario: no denominator** — *Given* a student with no eligible completed sessions, *When* I view their percentage, *Then* it shows N/A.

### US-11 Audited corrections
**As an** instructor **I want** to correct a mistaken record with a reason **so that** reports are accurate and accountable.

- **Scenario: correct** — *Given* a completed session and an enrolled student, *When* I change their status with a reason, *Then* the record changes and an audit row stores actor, old status, new status, reason and time.
- **Scenario: missing reason** — *Given* I leave the reason empty, *When* I submit, *Then* nothing changes.
- **Scenario: atomic** — *Given* the audit insert fails, *When* the correction runs, *Then* the record change is rolled back.
- **Scenario: no rescan override** — *Given* a student corrected to absent, *When* they rescan, *Then* the correction stands.

## Enablers

### US-13 Documented, tested project
**As an** assessor **I want** to run and inspect the project **so that** I can evaluate it.

- **Scenario: tests** — *Given* a clean checkout, *When* I run the test suite, *Then* all tests pass using temporary databases and a fake clock.
- **Scenario: demo data** — *Given* an empty database, *When* I run `seed-demo`, *Then* sample accounts and sessions exist; *When* the database is not empty, *Then* the command refuses.

### US-14 Public HTTPS deployment
**As an** instructor **I want** the app on a public HTTPS URL **so that** students can use their phone camera without my laptop.

- **Scenario: reachable** — *Given* the container is deployed, *When* I open the public URL, *Then* the landing page loads over HTTPS.
- **Scenario: secure config** — *Given* production settings, *When* the app starts without `SECRET_KEY`, *Then* it refuses to start; with `COOKIE_SECURE=1` session cookies are Secure.
- **Scenario: no demo credentials** — *Given* the production database, *When* it is created, *Then* it contains no seeded demo accounts.
- **Scenario: persistence** — *Given* the container restarts, *When* I sign in, *Then* previous data is still there.

## Stretch (Could Have, not in MVP)

### ST-01 Absence warning
**As a** student **I want** a warning when my attendance drops below a limit **so that** I can act before it is too late.

- **Scenario: warning** — *Given* a course limit of 75% and my percentage is 70%, *When* I open my dashboard, *Then* a warning names the course.
- **Scenario: no data** — *Given* my percentage is N/A, *When* I open my dashboard, *Then* no warning is shown.

### ST-02 CSV export
**As an** instructor **I want** to export a course report as CSV **so that** I can submit it to the registrar.

- **Scenario: export** — *Given* I am assigned to the course, *When* I click Export, *Then* I receive a CSV with one row per student and per-session status.
- **Scenario: authorization** — *Given* I am not assigned, *When* I request the export URL, *Then* access is denied.

### ST-03 Optional location check
**As an** instructor **I want** an optional room-location check **so that** remote check-in with a shared code is harder.

- **Scenario: inside radius** — *Given* the option is on, *When* a student checks in within the allowed radius, *Then* it succeeds.
- **Scenario: outside radius** — *Given* the option is on, *When* a student checks in outside it, *Then* it is rejected with a reason.
- **Scenario: consent** — *Given* the student denies location access, *When* they check in, *Then* the rejection explains why.

---

Stories created from user feedback are added to this file after the feedback sessions; see [user_feedback.md](user_feedback.md). Do not add them before real sessions happened.

Traceability: sprint reports map stories to files and tests; test names describe acceptance cases.
