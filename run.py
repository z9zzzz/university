import os
from dotenv import load_dotenv
load_dotenv()
from app import create_app
from app.extensions import db
app = create_app()

@app.cli.command("init-db")
def init_db_command():
    """Create database tables for a brand-new local install."""
    with app.app_context(): db.create_all()
    print("Database tables created. For ongoing changes use Flask-Migrate.")

@app.cli.command("seed-db")
def seed_db_command():
    from scripts.seed_db import seed
    with app.app_context(): seed()

@app.cli.command("create-admin")
def create_admin_command():
    from scripts.create_admin import create_admin
    with app.app_context(): create_admin()

@app.cli.command("reset-password")
def reset_password_command():
    """Interactively reset a local account password without email delivery."""
    from scripts.reset_password import reset_password
    with app.app_context(): reset_password()

if __name__ == "__main__":
    lab = app.config.get("PENTEST_LAB_MODE", False)
    host = "127.0.0.1" if lab else os.getenv("HOST", "127.0.0.1")
    if lab and host not in ("127.0.0.1", "localhost"):
        raise SystemExit("Pentest Lab Mode is restricted to loopback (127.0.0.1).")
    app.run(host=host, port=int(os.getenv("PORT", "5000")), debug=False)
