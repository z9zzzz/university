from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user
from app.auth.decorators import admin_required
from app.extensions import db
from app.models import User, Course, Enrollment, Grade, Complaint, Announcement, ContactMessage

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

@admin_bp.get("/")
@login_required
@admin_required
def dashboard():
    return render_template("admin/dashboard.html", title="Administration",
        student_count=User.query.filter_by(role="student").count(), course_count=Course.query.count(),
        enrollment_count=Enrollment.query.count(), complaint_count=Complaint.query.filter(Complaint.status != "resolved").count(),
        recent_complaints=Complaint.query.order_by(Complaint.created_at.desc()).limit(5).all())

@admin_bp.get("/profile")
@login_required
@admin_required
def profile(): return render_template("admin/profile.html", title="Administrator profile")

@admin_bp.get("/settings")
@login_required
@admin_required
def settings(): return render_template("admin/settings.html", title="System settings")

@admin_bp.get("/<resource>")
@login_required
@admin_required
def manage(resource):
    datasets = {"students": ("Students", User.query.filter_by(role="student").order_by(User.full_name).all()),
        "courses": ("Courses", Course.query.order_by(Course.course_code).all()),
        "enrollments": ("Enrollments", Enrollment.query.order_by(Enrollment.enrollment_date.desc()).all()),
        "grades": ("Grades", Grade.query.order_by(Grade.updated_at.desc()).all()),
        "complaints": ("Complaints", Complaint.query.order_by(Complaint.created_at.desc()).all()),
        "announcements": ("Announcements", Announcement.query.order_by(Announcement.created_at.desc()).all()),
        "contact-messages": ("Contact messages", ContactMessage.query.order_by(ContactMessage.created_at.desc()).all())}
    if resource not in datasets: abort(404)
    name, rows = datasets[resource]
    return render_template("admin/manage.html", title=name, resource=resource, rows=rows)

@admin_bp.get("/courses/new")
@login_required
@admin_required
def new_course(): return render_template("admin/course_form.html", title="Add course", course=None)

@admin_bp.get("/courses/<int:course_id>")
@login_required
@admin_required
def course_detail(course_id):
    course = db.get_or_404(Course, course_id)
    return render_template("admin/course_form.html", title=course.title, course=course, readonly=True)

@admin_bp.get("/courses/<int:course_id>/edit")
@login_required
@admin_required
def edit_course(course_id): return render_template("admin/course_form.html", title="Edit course", course=db.get_or_404(Course, course_id))

@admin_bp.get("/announcements/<int:announcement_id>/edit")
@login_required
@admin_required
def edit_announcement(announcement_id):
    item=db.get_or_404(Announcement, announcement_id)
    return render_template("admin/announcement_form.html",title="Edit announcement",announcement=item)

@admin_bp.get("/complaints/<int:complaint_id>")
@login_required
@admin_required
def complaint_detail(complaint_id):
    item=db.get_or_404(Complaint, complaint_id)
    return render_template("admin/complaint_detail.html",title="Complaint details",complaint=item)

@admin_bp.get("/students/<int:student_id>")
@login_required
@admin_required
def student_detail(student_id):
    user = User.query.filter_by(id=student_id, role="student").first_or_404()
    return render_template("admin/student_detail.html", title=user.full_name, student=user)
