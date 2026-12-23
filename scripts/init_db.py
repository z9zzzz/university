"""Explicit one-time database bootstrap helper.
Prefer Flask-Migrate commands: flask --app run.py db upgrade.
"""
from app import create_app
from app.extensions import db

def main():
    app=create_app()
    with app.app_context(): db.create_all()
    print("Database initialized. For schema updates, use Flask-Migrate.")

if __name__ == "__main__": main()
