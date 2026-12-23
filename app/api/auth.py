from flask import Blueprint, request
from flask_login import login_user, logout_user, current_user, login_required
from sqlalchemy import func
from app.extensions import db
from app.models import User
from app.utils.responses import success, failure
from app.utils.validators import clean_text, valid_email
import logging

auth_api = Blueprint("auth_api", __name__, url_prefix="/api/auth")
auth_log = logging.getLogger("university.auth")

def payload():
    return request.get_json(silent=True) or {}

def letter_grade(value):
    return "A" if value >= 90 else "B" if value >= 80 else "C" if value >= 70 else "D" if value >= 60 else "F"

@auth_api.post("/register")
def register():
    data = payload()
    try:
        name = clean_text(data.get("full_name"), "Full name", 2, 120)
        email = valid_email(data.get("email"))
        sid = clean_text(data.get("student_id"), "Student ID", 3, 40)
        department = clean_text(data.get("department"), "Department", 2, 100)
        year = clean_text(data.get("academic_year"), "Academic year", 2, 30)
        password = clean_text(data.get("password"), "Password", 10, 128)
        if password != data.get("confirm_password"):
            return failure("Passwords do not match", "PASSWORD_MISMATCH", 400)
        if not data.get("terms"):
            return failure("Accept the terms to continue", "TERMS_REQUIRED", 400)
        if User.query.filter(func.lower(User.email) == email).first() or User.query.filter_by(student_id=sid).first():
            return failure("Email or student ID is already registered", "ALREADY_EXISTS", 409)
        user = User(full_name=name, email=email, student_id=sid, department=department, academic_year=year, role="student", profile_image="/static/images/avatar.svg")
        user.set_password(password)
        db.session.add(user); db.session.commit()
        auth_log.info("registration_success user_id=%s", user.id)
        login_user(user)
        return success(user.to_dict(), "Account created", 201)
    except ValueError as exc:
        return failure(str(exc), "VALIDATION_ERROR", 400)
    except Exception:
        db.session.rollback()
        return failure("Unable to create account", "REGISTRATION_FAILED", 400)

@auth_api.post("/login")
def login():
    data = payload(); email = str(data.get("email", "")).strip().lower(); password = data.get("password", "")
    user = User.query.filter(func.lower(User.email) == email).first()
    if not user or not user.check_password(password) or not user.is_active:
        auth_log.warning("login_failure email_hash=%s", __import__('hashlib').sha256(email.encode()).hexdigest()[:12])
        return failure("Email or password is incorrect", "INVALID_CREDENTIALS", 401)
    login_user(user, remember=bool(data.get("remember")))
    auth_log.info("login_success user_id=%s", user.id)
    return success(user.to_dict(), "Signed in")

@auth_api.post("/logout")
@login_required
def logout():
    uid = current_user.id
    logout_user()
    auth_log.info("logout user_id=%s", uid)
    return success({}, "Signed out")

@auth_api.get("/me")
@login_required
def me(): return success(current_user.to_dict(include_private=True))

@auth_api.post("/change-password")
@login_required
def change_password():
    data = payload(); old = data.get("current_password", ""); new = data.get("new_password", "")
    if not current_user.check_password(old): return failure("Current password is incorrect", "INVALID_PASSWORD", 400)
    try: new = clean_text(new, "New password", 10, 128)
    except ValueError as exc: return failure(str(exc), "VALIDATION_ERROR", 400)
    if new == old: return failure("Choose a different password", "PASSWORD_REUSE", 400)
    current_user.set_password(new); db.session.commit()
    return success({}, "Password updated")

@auth_api.post("/forgot-password")
def forgot_password():
    # No email transport or reset token is configured in this local-only build.
    return success({}, "If the account exists, contact the local administrator. Email delivery is not configured.")
