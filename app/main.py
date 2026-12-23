from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user
main_bp = Blueprint("main", __name__)

@main_bp.get("/")
def home():
    from app.models import Course, Announcement, User
    return render_template("home.html", title="Northstar University", courses=Course.query.filter_by(is_active=True).limit(4).all(),
        student_total=User.query.filter_by(role="student").count(), course_total=Course.query.filter_by(is_active=True).count(),
        announcements=Announcement.query.filter(Announcement.is_published.is_(True), Announcement.target_audience == "all").order_by(Announcement.created_at.desc()).limit(3).all())

@main_bp.get("/portal")
def portal():
    if not current_user.is_authenticated: return redirect(url_for("auth.login_page"))
    return redirect(url_for("admin.dashboard") if current_user.role == "admin" else url_for("student.dashboard"))
