from flask import Blueprint, request
from flask_login import current_user
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.auth.decorators import student_required
from app.models import User, Course, Enrollment, Grade, Complaint
from app.utils.responses import success, failure
from app.utils.validators import clean_text, valid_email, paginate

student_api = Blueprint("student_api", __name__, url_prefix="/api/student")

@student_api.get("/me")
@student_required
def get_me(): return success(current_user.to_dict(include_private=True))

@student_api.patch("/me")
@student_required
def patch_me():
    data = request.get_json(silent=True) or {}
    try:
        if "full_name" in data: current_user.full_name = clean_text(data["full_name"], "Full name", 2, 120)
        if "email" in data:
            email = valid_email(data["email"])
            if User.query.filter(User.email.ilike(email), User.id != current_user.id).first(): return failure("Email already in use", "ALREADY_EXISTS", 409)
            current_user.email = email
        if "phone" in data: current_user.phone = clean_text(data["phone"], "Phone", 5, 32, required=False)
        if "department" in data: current_user.department = clean_text(data["department"], "Department", 2, 100)
        if "academic_year" in data: current_user.academic_year = clean_text(data["academic_year"], "Academic year", 2, 30)
        db.session.commit(); return success(current_user.to_dict(include_private=True), "Profile saved")
    except ValueError as exc: return failure(str(exc), "VALIDATION_ERROR", 400)

@student_api.get("/me/enrollments")
@student_required
def my_enrollments():
    return paginate(Enrollment.query.filter_by(student_id=current_user.id).order_by(Enrollment.enrollment_date.desc()), lambda x: x.to_dict())

@student_api.post("/enrollments")
@student_required
def enroll():
    data = request.get_json(silent=True) or {}
    try: course_id = int(data.get("course_id"))
    except (ValueError, TypeError): return failure("A valid course_id is required", "VALIDATION_ERROR", 400)
    course = Course.query.filter_by(id=course_id, is_active=True).first()
    if not course: return failure("Course not found", "NOT_FOUND", 404)
    if Enrollment.query.filter_by(student_id=current_user.id, course_id=course_id).first(): return failure("Already enrolled", "DUPLICATE_ENROLLMENT", 409)
    seats = Enrollment.query.filter_by(course_id=course_id, status="enrolled").count()
    if seats >= course.capacity: return failure("Course is full", "COURSE_FULL", 409)
    row = Enrollment(student_id=current_user.id, course_id=course_id)
    db.session.add(row)
    try: db.session.commit()
    except IntegrityError:
        db.session.rollback(); return failure("Already enrolled", "DUPLICATE_ENROLLMENT", 409)
    return success(row.to_dict(), "Enrolled successfully", 201)

@student_api.delete("/enrollments/<int:enrollment_id>")
@student_required
def drop_enrollment(enrollment_id):
    row = Enrollment.query.filter_by(id=enrollment_id, student_id=current_user.id).first()
    if not row: return failure("Enrollment not found", "NOT_FOUND", 404)
    db.session.delete(row); db.session.commit(); return success({}, "Enrollment removed")

@student_api.get("/me/grades")
@student_required
def my_grades(): return paginate(Grade.query.filter_by(student_id=current_user.id).order_by(Grade.academic_year.desc()), lambda x: x.to_dict())

@student_api.get("/me/complaints")
@student_required
def my_complaints(): return paginate(Complaint.query.filter_by(student_id=current_user.id).order_by(Complaint.created_at.desc()), lambda x: x.to_dict())

@student_api.post("/complaints")
@student_required
def submit_complaint():
    data = request.get_json(silent=True) or {}
    try:
        item = Complaint(student_id=current_user.id, subject=clean_text(data.get("subject"), "Subject", 3, 160),
            message=clean_text(data.get("message"), "Message", 10, 4000), category=clean_text(data.get("category", "general"), "Category", 2, 40))
        db.session.add(item); db.session.commit(); return success(item.to_dict(), "Request submitted", 201)
    except ValueError as exc: return failure(str(exc), "VALIDATION_ERROR", 400)

@student_api.get("/complaints/<int:complaint_id>")
@student_required
def get_complaint(complaint_id):
    item = Complaint.query.filter_by(id=complaint_id, student_id=current_user.id).first()
    return success(item.to_dict()) if item else failure("Complaint not found", "NOT_FOUND", 404)
