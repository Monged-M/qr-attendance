# Deployment (public HTTPS URL)

Phone cameras only work on `localhost` or HTTPS, so the demo app must be reachable over HTTPS. Any host that runs a Docker image and gives free TLS works. Example: **Render** (Web Service from Dockerfile) or **Fly.io**.

## Environment
| Variable | Value |
|---|---|
| `SECRET_KEY` | long random value (`python -c "import secrets;print(secrets.token_hex(32))"`), keep it stable |
| `COOKIE_SECURE` | `1` (already the Dockerfile default) |
| `INSTANCE_PATH` | `/data` (already the default); mount a persistent disk/volume here |
| `UNIVERSITY_EMAIL_DOMAIN` | optional, e.g. `university.edu` |
| `PORT` | provided by the host or defaults to 8000 |

SQLite stores data in `/data/attendance.db`. Without a persistent volume, data is lost on every deploy; free tiers without disks are fine only for a throwaway demo. Run one instance.

## Local container test
```sh
docker build -t qr-attendance .
docker run --rm -p 8000:8000 -e SECRET_KEY=local-test -e COOKIE_SECURE=0 -v qrdata:/data qr-attendance
```
Open http://localhost:8000.

## First administrator (never seed demo accounts in production)
Use the host's shell/console on the running container:
```sh
flask --app wsgi create-user --role admin --name "Course Admin" --email admin@your-university.edu
```
Then create instructors the same way (`--role instructor`); students self-register.

## After deploy
1. Open the URL on a phone, register a student, confirm the camera prompt appears on the Scan page.
2. Run the full flow from the README demo section on the deployed app and record any issue.
3. Put the URL in the README, the evaluation form, and `docs/user_feedback.md`.
4. When CI is green on `master` and the deployed check passed: `git tag -a v1.0 -m "v1.0" && git push origin v1.0`.

## Repository, branch protection, PRs
```sh
git branch -M master
git remote add origin https://github.com/<owner>/<repo>.git
git push -u origin master
```
In GitHub: Settings > Branches > add rule for `master`: require a pull request with 1 approval, require the `lint`, `test` and `docker` checks. Add every member as collaborator. From now on every member works in a branch and opens a PR; do not rewrite the first commits' author, and do not make commits for people who did not do the work.
