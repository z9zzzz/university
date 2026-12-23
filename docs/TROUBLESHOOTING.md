# Troubleshooting

- **PowerShell blocks activation:** in the current shell only, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate `.\.venv\Scripts\Activate.ps1`.
- **`flask` command not found:** activate the virtual environment and use `python -m pip install -r requirements.txt`; alternatively run `python -m flask --app run.py db upgrade`.
- **Missing tables:** from the project root run `flask --app run.py db upgrade`. Migrations are not executed automatically at app startup.
- **No admin account:** run `flask --app run.py create-admin` and enter an email/password, or populate `ADMIN_EMAIL` and `ADMIN_PASSWORD` in `.env` before `seed-db`.
- **Reset a password locally:** have the local administrator run `flask --app run.py reset-password` from the project root. Select the account by email and enter the new password interactively; no reset email is sent.
- **`ADMIN_EMAIL` already belongs to a student:** the seeder will not promote the existing account or attempt a duplicate insert. Choose a different administrator email and run `flask --app run.py create-admin`.
- **Student sign-in fails:** the seeded accounts exist only after `seed-db`; test email range is `student01@northstar.local` through `student10@northstar.local`, password `Student123!`.
- **CSRF 400 on API write:** load a first-party portal page and allow its JavaScript client to send the page's token from the CSRF meta element. Do not disable CSRF in normal mode.
- **Images missing:** restore `app/static/images/` from the project archive; assets are local and no CDN is needed.
- **Lab routes return 404:** expected unless `PENTEST_LAB_MODE=true` and the service was restarted. The lab is intentionally restricted to loopback.
- **Port 5000 is busy:** set `PORT=5001` in `.env` and restart; browse to `http://127.0.0.1:5001`.
