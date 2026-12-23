"""Deliberately vulnerable demonstrations over synthetic lab-only data.
Never connected to production application models or user accounts.
"""
import sqlite3
from pathlib import Path
from flask import Blueprint, request, abort, render_template_string, current_app
lab_bp = Blueprint("lab", __name__, url_prefix="/lab")

LAB_USERS = {"1001": {"id":"1001", "name":"Synthetic Student A", "record":"LAB-ONLY-ALPHA"},
             "1002": {"id":"1002", "name":"Synthetic Student B", "record":"LAB-ONLY-BETA"}}

def local_only():
    if not current_app.config.get("PENTEST_LAB_MODE") or request.remote_addr not in ("127.0.0.1", "::1"):
        abort(404)

@lab_bp.before_request
def protect_lab(): local_only()

@lab_bp.after_request
def lab_warning(response):
    response.headers["X-Pentest-Lab-Warning"] = "INTENTIONALLY VULNERABLE LOCAL TRAINING ROUTE"
    return response

@lab_bp.get("/")
def index():
    return render_template_string('''<!doctype html><title>Local Pentest Lab</title><h1>Intentionally Vulnerable Local Lab</h1><p>Training data only. Never expose this service beyond loopback.</p><ul><li><a href="/lab/idor/1001">IDOR synthetic record</a></li><li><a href="/lab/admin-preview">Broken access control demo</a></li><li><a href="/lab/sql?q=student">Unsafe SQL demo</a></li><li><a href="/lab/secure/sql?q=student">Parameterized SQL example</a></li><li><a href="/lab/reflection?value=hello">Input handling demo</a></li><li><a href="/lab/session-demo">Session review notes</a></li><li><a href="/lab/info-demo">Information disclosure demo</a></li><li><a href="/lab/config-demo">Configuration demo</a></li></ul><p>Every record shown here is synthetic and isolated.</p>''')

@lab_bp.get("/idor/<record_id>")
def idor(record_id):
    # Intentionally lacks ownership checks; data is limited to two constants above.
    return {"vulnerability":"IDOR / BOLA", "record":LAB_USERS.get(record_id, {"error":"not found"}),
            "lesson":"The secure application derives ownership from current_user and filters by both record ID and owner ID."}

@lab_bp.get("/admin-preview")
def broken_access():
    # Training-only preview with no access check, no admin capability, and no real data.
    return {"vulnerability":"Broken access control", "synthetic_admin_panel":True,
            "lesson":"Protected admin routes must verify roles on the server for every request."}

@lab_bp.get("/sql")
def unsafe_sql():
    # The query runs only against a temporary, lab-only SQLite table with synthetic rows.
    db_path = Path(current_app.instance_path) / "pentest_lab.sqlite"
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS lab_users (name TEXT, department TEXT)")
        if conn.execute("SELECT COUNT(*) FROM lab_users").fetchone()[0] == 0:
            conn.executemany("INSERT INTO lab_users VALUES (?, ?)", [("Synthetic Learner", "Science"),("Training Account", "Arts")])
            conn.commit()
        term = request.args.get("q", "")
        # Deliberately unsafe string interpolation for local injection practice.
        rows = conn.execute("SELECT name, department FROM lab_users WHERE name LIKE '%" + term + "%'").fetchall()
        return {"vulnerability":"SQL injection", "rows":[{"name":r[0],"department":r[1]} for r in rows],
                "lesson":"Replace concatenation with a parameterized query; never reuse this code in the secure application."}
    except sqlite3.Error as exc:
        return {"error":"Lab query rejected", "detail":str(exc)[:240]}, 400
    finally: conn.close()

@lab_bp.get("/secure/sql")
def safe_sql():
    db_path = Path(current_app.instance_path) / "pentest_lab.sqlite"
    conn=sqlite3.connect(db_path)
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS lab_users (name TEXT, department TEXT)")
        if conn.execute("SELECT COUNT(*) FROM lab_users").fetchone()[0] == 0:
            conn.executemany("INSERT INTO lab_users VALUES (?, ?)", [("Synthetic Learner", "Science"),("Training Account", "Arts")]); conn.commit()
        rows=conn.execute("SELECT name, department FROM lab_users WHERE name LIKE ?", ("%"+request.args.get("q", "")+"%",)).fetchall()
        return {"vulnerability":"Parameterized SQL example", "rows":[{"name":r[0],"department":r[1]} for r in rows]}
    finally: conn.close()

@lab_bp.get("/reflection")
def reflection():
    # Controlled reflected-input exercise. It returns text/plain to prevent browser execution.
    value=request.args.get("value", "")[:200]
    return {"vulnerability":"Input validation and output encoding", "received_value":value,
            "lesson":"The secure application validates lengths and relies on template autoescaping; APIs return JSON."}

@lab_bp.get("/session-demo")
def session_demo():
    return {"vulnerability":"Session and authentication testing", "test_accounts":[{"email":"lab-a@example.test","password":"SyntheticOnly!"}],
            "note":"These are inert training credentials and are not application login accounts. Check session cookie flags on the main app."}

@lab_bp.get("/info-demo")
def info_demo(): return {"vulnerability":"Information disclosure", "sample":"Synthetic stack trace: LabOnlyError at demo.py:1", "note":"No secrets, paths, or real user data are returned."}

@lab_bp.get("/config-demo")
def config_demo(): return {"vulnerability":"Security misconfiguration", "sample":"This training response intentionally carries a lab warning header; compare secure response headers on other routes."}
