# COMP 3613 — Task #55 production safety and deployment runbook

**Scope:** Readiness for the Task #57 deployment; this task does NOT itself deploy the application.

## Settings required on Render

- `ENV=production`
- `DATABASE_URI` from the **private Render PostgreSQL database** (do not publish it).
- `SECRET_KEY` a unique, high-entropy value generated privately for the Render service (at least 32 characters; the example default is refused).
- `CONFIG_PASSWORD` empty or unset. The `/config` panel is disabled in production regardless.
- `BOOTSTRAP_USERS_JSON` is an **optional, temporary secret environment variable** for initial demonstration accounts. Remove it after successful first boot. Do not commit it, screenshot it, or print it.

### Setting up first-run demonstration accounts

Generate three **distinct, long, random passwords** privately. In Render's private environment-variable editor, add a temporary `BOOTSTRAP_USERS_JSON` value using this JSON *shape* (replace all placeholders with private values):

```json
[
  {"username":"showcase_admin","email":"showcase-admin@example.org","password":"<PRIVATE_RANDOM_PASSWORD_1>","role":"admin"},
  {"username":"showcase_landlord","email":"showcase-landlord@example.org","password":"<PRIVATE_RANDOM_PASSWORD_2>","role":"landlord"},
  {"username":"showcase_student","email":"showcase-student@example.org","password":"<PRIVATE_RANDOM_PASSWORD_3>","role":"student","student_id":"DEMO-2026"}
]
```

Each password must be at least 16 characters. The three accounts are inserted once, without resetting existing credentials. There are **no known default passwords in production**. If user accounts with the old documented development emails are present, startup rejects this bootstrap and you must secure/remove them before proceeding. Never reuse actual student credentials or private data.

**Important:** Bootstrap sets the demonstration student's eligibility directly from the private deployment configuration. Use only disposable demo identities; this is not a substitute for real university enrollment verification. After a successful launch, **remove `BOOTSTRAP_USERS_JSON`** from Render settings and redeploy/restart to ensure credentials are no longer stored as bootstrap configuration. Existing account passwords will still work; credentials are hashed in the database.

### Startup and data preservation

The production start command is:

```sh
python manage.py init --no-drop --no-seed && python manage.py run --host 0.0.0.0 --port $PORT
```

**Never** use `python manage.py init` without `--no-drop` in production. The code also refuses destructive initialization in production. Startup creates any missing tables, but does not drop existing tables or add known development accounts.

### Deployment checks for Task #57

1. Make sure the production secrets and database URL are set privately.
2. Confirm `/health` gives HTTP 200. **Note:** This health endpoint is not a full database readiness check.
3. Confirm the first admin, landlord and student accounts can log in. Don't expose credentials in reports.
4. Perform the listing lifecycle demo: landlord submits → admin approves → landlord activates → student browses and messages.
5. Test rejection, invalid transitions, permissions, admin hold and reverification, and mobile layout.
6. Confirm `/config` is unavailable in production, even if a `CONFIG_PASSWORD` variable exists.
7. Remove the one-time bootstrap JSON from Render settings after initial provisioning.
8. Record deployed URL, code commit SHA, and test evidence for Tasks #58, #59 and #69.

## Local verification and review

Run before merging Task #55:

```powershell
python -m pytest tests/test_task55_production_safety.py -q
python -m pytest tests -q
```

Commit only the code, tests, and documentation; never commit `.env` or passwords. Submit a pull request and have the owner review it before merging into `main`.
