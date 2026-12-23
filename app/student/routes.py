from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user
from app.auth.decorators import student_required
from app.models import Course, Enrollment, Grade, Complaint, Announcement

student_bp = Blueprint("student", __name__, url_prefix="/student")

@student_bp.get("/")
@login_required
@student_required
def dashboard():
    return render_template("student/dashboard.html", title="Student dashboard",
        enrollment_count=Enrollment.query.filter_by(student_id=current_user.id, status="enrolled").count(),
        grade_count=Grade.query.filter_by(student_id=current_user.id).count(),
        complaint_count=Complaint.query.filter_by(student_id=current_user.id).count(),
        announcements=Announcement.query.filter(Announcement.is_published.is_(True), Announcement.target_audience.in_(["all","students"])).order_by(Announcement.created_at.desc()).limit(3).all())

@student_bp.get("/profile")
@login_required
@student_required
def profile(): return render_template("student/profile.html", title="My profile")

@student_bp.get("/courses")
@login_required
@student_required
def courses(): return render_template("student/courses.html", title="Explore courses", courses=Course.query.filter_by(is_active=True).order_by(Course.course_code).all())

@student_bp.get("/courses/<int:course_id>")
@login_required
@student_required
def course_detail(course_id):
    course=Course.query.filter_by(id=course_id,is_active=True).first_or_404()
    enrolled=Enrollment.query.filter_by(student_id=current_user.id,course_id=course.id).first() is not None
    return render_template("student/course_detail.html",title=course.title,course=course,enrolled=enrolled)

@student_bp.get("/enrollments")
@login_required
@student_required
def enrollments(): return render_template("student/enrollments.html", title="My enrollments", enrollments=Enrollment.query.filter_by(student_id=current_user.id).all())

@student_bp.get("/grades")
@login_required
@student_required
def grades(): return render_template("student/grades.html", title="My grades", grades=Grade.query.filter_by(student_id=current_user.id).all())

@student_bp.get("/announcements")
@login_required
@student_required
def announcements(): return render_template("student/announcements.html", title="Announcements", announcements=Announcement.query.filter(Announcement.is_published.is_(True), Announcement.target_audience.in_(["all","students"])).order_by(Announcement.created_at.desc()).all())

@student_bp.get("/complaints")
@login_required
@student_required
def complaints(): return render_template("student/complaints.html", title="My requests", complaints=Complaint.query.filter_by(student_id=current_user.id).order_by(Complaint.created_at.desc()).all())
