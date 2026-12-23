# Installation and local setup

## Requirements

Windows 10/11, Python 3.12+, PowerShell, and an internet connection only for installing the Python packages. Runtime storage is a local SQLite file.

## Setup

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set a long random `SECRET_KEY` in `.env`. Keep `.env` private and out of source control. For a pre-provisioned admin set `ADMIN_EMAIL`, `ADMIN_PASSWORD`, and optionally `ADMIN_NAME`. If `ADMIN_PASSWORD` remains empty, use the interactive admin command.

```powershell
flask --app run.py db upgrade
flask --app run.py seed-db
flask --app run.py create-admin
python run.py
```

The site binds to `127.0.0.1:5000`. `seed-db` inserts synthetic students and course data once. Re-running it does not overwrite data. Test student accounts use `Student123!`; do not use them outside a local development machine. The administrator command asks for credentials without echoing the password when environment values are absent.

Email delivery is intentionally not configured. If an account holder requests a reset, a local administrator can run `flask --app run.py reset-password`, select the account by email, and enter a new password interactively. The public page does not reveal whether an account exists.

## Migrations

Migrations are checked in. After model changes, create and apply a new revision:

```powershell
flask --app run.py db migrate -m "meaningful change"
flask --app run.py db upgrade
```

To inspect database migration state, run `flask --app run.py db current`.

## Pentest Lab

Set `PENTEST_LAB_MODE=true` in `.env`, restart with `python run.py`, and visit `/lab/`. The development entry point explicitly binds this mode to loopback. Restore `false` after the exercise and restart. Do not put the lab behind a public reverse proxy.

## Test

```powershell
pytest -q
```
