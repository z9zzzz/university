from flask import Blueprint, request
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from flask_login import current_user
from app.extensions import db
from app.auth.decorators import admin_required
from app.models import User, Course, Enrollment, Grade, Complaint, Announcement, ContactMessage
from app.utils.responses import success, failure
from app.utils.validators import clean_text, valid_email, paginate
import logging

admin_api = Blueprint("admin_api", __name__, url_prefix="/api/admin")
audit = logging.getLogger("university.admin")

def data(): return request.get_json(silent=True) or {}
def audit_change(action, obj_type, obj_id): audit.info("admin_id=%s action=%s object=%s:%s", current_user.id, action, obj_type, obj_id)
def grade_letter(value): return "A" if value >= 90 else "B" if value >= 80 else "C" if value >= 70 else "D" if value >= 60 else "F"

@admin_api.get("/dashboard")
@admin_required
def dashboard():
    return success({"students":User.query.filter_by(role="student").count(), "courses":Course.query.filter_by(is_active=True).count(),
        "enrollments":Enrollment.query.filter_by(status="enrolled").count(), "open_complaints":Complaint.query.filter(Complaint.status != "resolved").count(),
        "announcements":Announcement.query.filter_by(is_published=True).count()})

@admin_api.get("/students")
@admin_required
def students():
    q = User.query.filter_by(role="student")
    search = request.args.get("q", "").strip()
    if search: q = q.filter(or_(User.full_name.ilike(f"%{search}%"), User.email.ilike(f"%{search}%"), User.student_id.ilike(f"%{search}%")))
    status = request.args.get("active")
    if status in ("true", "false"): q = q.filter_by(is_active=status == "true")
    return paginate(q.order_by(User.full_name), lambda u:u.to_dict(include_private=True))

@admin_api.get("/students/<int:student_id>")
@admin_required
def student_detail(student_id):
    u = User.query.filter_by(id=student_id, role="student").first()
    return success(u.to_dict(include_private=True)) if u else failure("Student not found", "NOT_FOUND", 404)

@admin_api.patch("/students/<int:student_id>")
@admin_required
def update_student(student_id):
    u = User.query.filter_by(id=student_id, role="student").first()
    if not u: return failure("Student not found", "NOT_FOUND", 404)
    d = data()
    try:
        if "full_name" in d: u.full_name = clean_text(d["full_name"], "Full name", 2, 120)
        if "email" in d:
            email = valid_email(d["email"])
            if User.query.filter(User.email.ilike(email), User.id != u.id).first(): return failure("Email already in use", "ALREADY_EXISTS", 409)
            u.email = email
        if "department" in d: u.department = clean_text(d["department"], "Department", 2, 100)
        if "academic_year" in d: u.academic_year = clean_text(d["academic_year"], "Academic year", 2, 30)
        if "is_active" in d: u.is_active = bool(d["is_active"])
        db.session.commit(); audit_change("update", "student", u.id); return success(u.to_dict(include_private=True), "Student updated")
    except ValueError as exc: return failure(str(exc), "VALIDATION_ERROR", 400)

@admin_api.get("/courses")
@admin_required
def courses():
    q = Course.query
    search = request.args.get("q", "").strip()
    if search: q = q.filter(or_(Course.title.ilike(f"%{search}%"), Course.course_code.ilike(f"%{search}%"), Course.department.ilike(f"%{search}%")))
    return paginate(q.order_by(Course.course_code), lambda c:c.to_dict())

@admin_api.post("/courses")
@admin_required
def create_course():
    d = data()
    try:
        c = Course(course_code=clean_text(d.get("course_code"), "Course code", 2, 24).upper(),
            title=clean_text(d.get("title"), "Title", 3, 160), description=clean_text(d.get("description", ""), "Description", 0, 5000, False),
            department=clean_text(d.get("department"), "Department", 2, 100), instructor=clean_text(d.get("instructor"), "Instructor", 2, 120),
            credit_hours=int(d.get("credit_hours", 3)), capacity=int(d.get("capacity", 40)), image=d.get("image"), is_active=bool(d.get("is_active", True)))
        if not 1 <= c.credit_hours <= 12 or not 1 <= c.capacity <= 1000: return failure("Invalid credits or capacity", "VALIDATION_ERROR", 400)
        db.session.add(c); db.session.commit(); audit_change("create", "course", c.id); return success(c.to_dict(), "Course created", 201)
    except (ValueError, TypeError) as exc: db.session.rollback(); return failure(str(exc) or "Invalid course fields", "VALIDATION_ERROR", 400)
    except IntegrityError: db.session.rollback(); return failure("Course code already exists", "ALREADY_EXISTS", 409)

@admin_api.get("/courses/<int:course_id>")
@admin_required
def get_course(course_id):
    c = db.session.get(Course, course_id)
    return success(c.to_dict()) if c else failure("Course not found", "NOT_FOUND", 404)

@admin_api.patch("/courses/<int:course_id>")
@admin_required
def update_course(course_id):
    c = db.session.get(Course, course_id)
    if not c: return failure("Course not found", "NOT_FOUND", 404)
    d = data()
    try:
        for key, limit in (("title",160),("description",5000),("department",100),("instructor",120)):
            if key in d: setattr(c, key, clean_text(d[key], key.replace("_"," ").title(), 0 if key=="description" else 2, limit, key!="description"))
        if "course_code" in d: c.course_code=clean_text(d["course_code"], "Course code", 2, 24).upper()
        if "credit_hours" in d: c.credit_hours=int(d["credit_hours"])
        if "capacity" in d: c.capacity=int(d["capacity"])
        if "is_active" in d: c.is_active=bool(d["is_active"])
        if not 1 <= c.credit_hours <= 12 or not 1 <= c.capacity <= 1000: return failure("Invalid credits or capacity", "VALIDATION_ERROR", 400)
        db.session.commit(); audit_change("update", "course", c.id); return success(c.to_dict(), "Course updated")
    except (ValueError, TypeError) as exc: db.session.rollback(); return failure(str(exc), "VALIDATION_ERROR", 400)
    except IntegrityError: db.session.rollback(); return failure("Course code already exists", "ALREADY_EXISTS", 409)

@admin_api.delete("/courses/<int:course_id>")
@admin_required
def delete_course(course_id):
    c = db.session.get(Course, course_id)
    if not c: return failure("Course not found", "NOT_FOUND", 404)
    ident=c.id; db.session.delete(c); db.session.commit(); audit_change("delete", "course", ident); return success({}, "Course deleted")

@admin_api.get("/enrollments")
@admin_required
def enrollments():
    q = Enrollment.query
    if request.args.get("course_id", "").isdigit(): q=q.filter_by(course_id=int(request.args["course_id"]))
    if request.args.get("student_id", "").isdigit(): q=q.filter_by(student_id=int(request.args["student_id"]))
    return paginate(q.order_by(Enrollment.enrollment_date.desc()), lambda e:e.to_dict())

@admin_api.get("/grades")
@admin_required
def grades():
    q=Grade.query
    if request.args.get("student_id", "").isdigit(): q=q.filter_by(student_id=int(request.args["student_id"]))
    return paginate(q.order_by(Grade.updated_at.desc()), lambda g:g.to_dict())

@admin_api.post("/grades")
@admin_required
def assign_grade():
    d=data()
    try:
        sid=int(d.get("student_id")); cid=int(d.get("course_id")); val=float(d.get("grade_value"))
        if not 0 <= val <= 100: raise ValueError("Grade must be between 0 and 100")
        if not User.query.filter_by(id=sid, role="student").first() or not db.session.get(Course,cid): return failure("Student or course not found", "NOT_FOUND", 404)
        g=Grade(student_id=sid, course_id=cid, grade_value=val, letter_grade=grade_letter(val),
            semester=clean_text(d.get("semester", "Fall"), "Semester", 2, 30), academic_year=clean_text(d.get("academic_year", "2026-2027"), "Academic year", 4, 20),
            comments=clean_text(d.get("comments", ""), "Comments", 0, 1000, False))
        db.session.add(g); db.session.commit(); audit_change("create", "grade", g.id); return success(g.to_dict(), "Grade recorded", 201)
    except (ValueError, TypeError) as exc: db.session.rollback(); return failure(str(exc), "VALIDATION_ERROR", 400)
    except IntegrityError: db.session.rollback(); return failure("A grade already exists for this student, course, and term", "ALREADY_EXISTS", 409)

@admin_api.patch("/grades/<int:grade_id>")
@admin_required
def update_grade(grade_id):
    g=db.session.get(Grade,grade_id)
    if not g: return failure("Grade not found", "NOT_FOUND", 404)
    d=data()
    try:
        if "grade_value" in d:
            g.grade_value=float(d["grade_value"])
            if not 0 <= g.grade_value <= 100: raise ValueError("Grade must be between 0 and 100")
            g.letter_grade=grade_letter(g.grade_value)
        if "semester" in d: g.semester=clean_text(d["semester"], "Semester", 2, 30)
        if "academic_year" in d: g.academic_year=clean_text(d["academic_year"], "Academic year", 4, 20)
        if "comments" in d: g.comments=clean_text(d["comments"], "Comments", 0, 1000, False)
        db.session.commit(); audit_change("update", "grade", g.id); return success(g.to_dict(), "Grade updated")
    except (ValueError, TypeError) as exc: db.session.rollback(); return failure(str(exc), "VALIDATION_ERROR", 400)

@admin_api.get("/complaints")
@admin_required
def complaints():
    q=Complaint.query
    status=request.args.get("status", "")
    if status: q=q.filter_by(status=status)
    return paginate(q.order_by(Complaint.created_at.desc()), lambda c:c.to_dict())

@admin_api.get("/complaints/<int:complaint_id>")
@admin_required
def complaint_detail(complaint_id):
    c=db.session.get(Complaint,complaint_id)
    return success(c.to_dict()) if c else failure("Complaint not found", "NOT_FOUND", 404)

@admin_api.patch("/complaints/<int:complaint_id>")
@admin_required
def update_complaint(complaint_id):
    c=db.session.get(Complaint,complaint_id)
    if not c: return failure("Complaint not found", "NOT_FOUND", 404)
    d=data()
    if "status" in d:
        if d["status"] not in ("open","in_progress","resolved"): return failure("Invalid status", "VALIDATION_ERROR", 400)
        c.status=d["status"]
    if "admin_response" in d:
        try: c.admin_response=clean_text(d["admin_response"], "Response", 0, 4000, False)
        except ValueError as exc: return failure(str(exc), "VALIDATION_ERROR", 400)
    db.session.commit(); audit_change("update", "complaint", c.id); return success(c.to_dict(), "Complaint updated")

@admin_api.get("/announcements")
@admin_required
def announcements(): return paginate(Announcement.query.order_by(Announcement.created_at.desc()), lambda a:a.to_dict())

@admin_api.post("/announcements")
@admin_required
def create_announcement():
    d=data()
    try:
        a=Announcement(title=clean_text(d.get("title"), "Title", 3, 180), content=clean_text(d.get("content"), "Content", 5, 8000),
            author_id=current_user.id, target_audience=clean_text(d.get("target_audience", "all"), "Audience", 2, 30), is_published=bool(d.get("is_published", True)))
        if a.target_audience not in ("all","students","staff"): return failure("Invalid target audience", "VALIDATION_ERROR", 400)
        db.session.add(a); db.session.commit(); audit_change("create", "announcement", a.id); return success(a.to_dict(), "Announcement published", 201)
    except ValueError as exc: return failure(str(exc), "VALIDATION_ERROR", 400)

@admin_api.patch("/announcements/<int:announcement_id>")
@admin_required
def update_announcement(announcement_id):
    a=db.session.get(Announcement,announcement_id)
    if not a: return failure("Announcement not found", "NOT_FOUND", 404)
    d=data()
    try:
        if "title" in d: a.title=clean_text(d["title"], "Title", 3, 180)
        if "content" in d: a.content=clean_text(d["content"], "Content", 5, 8000)
        if "target_audience" in d:
            audience=clean_text(d["target_audience"], "Audience", 2, 30)
            if audience not in ("all","students","staff"): return failure("Invalid target audience", "VALIDATION_ERROR", 400)
            a.target_audience=audience
        if "is_published" in d: a.is_published=bool(d["is_published"])
        db.session.commit(); audit_change("update", "announcement", a.id); return success(a.to_dict(), "Announcement updated")
    except ValueError as exc: return failure(str(exc), "VALIDATION_ERROR", 400)

@admin_api.delete("/announcements/<int:announcement_id>")
@admin_required
def delete_announcement(announcement_id):
    a=db.session.get(Announcement,announcement_id)
    if not a: return failure("Announcement not found", "NOT_FOUND", 404)
    ident=a.id; db.session.delete(a); db.session.commit(); audit_change("delete", "announcement", ident); return success({}, "Announcement deleted")

@admin_api.get("/contact-messages")
@admin_required
def contact_messages(): return paginate(ContactMessage.query.order_by(ContactMessage.created_at.desc()), lambda m:{"id":m.id,"name":m.name,"email":m.email,"subject":m.subject,"message":m.message,"status":m.status,"created_at":m.created_at.isoformat()})

@admin_api.patch("/contact-messages/<int:message_id>")
@admin_required
def update_contact_message(message_id):
    m=db.session.get(ContactMessage,message_id)
    if not m: return failure("Message not found", "NOT_FOUND", 404)
    status=data().get("status")
    if status not in ("new","reviewed","closed"): return failure("Invalid status", "VALIDATION_ERROR", 400)
    m.status=status; db.session.commit(); audit_change("update", "contact_message", m.id); return success({"id":m.id,"status":m.status}, "Message updated")
