from flask import Blueprint, request
from sqlalchemy import or_
from app.extensions import db
from app.models import Course, Announcement, ContactMessage
from app.utils.responses import success, failure
from app.utils.validators import clean_text, valid_email, paginate

public_api = Blueprint("public_api", __name__, url_prefix="/api")

@public_api.get("/health")
def health(): return success({"status":"ok", "service":"university-portal"})

@public_api.get("/courses")
def courses():
    query = Course.query.filter_by(is_active=True)
    q = request.args.get("q", "").strip()
    if q: query = query.filter(or_(Course.title.ilike(f"%{q}%"), Course.course_code.ilike(f"%{q}%"), Course.department.ilike(f"%{q}%")))
    department = request.args.get("department", "").strip()
    if department: query = query.filter(Course.department.ilike(department))
    return paginate(query.order_by(Course.course_code), lambda x: x.to_dict())

@public_api.get("/courses/<int:course_id>")
def course(course_id):
    item = Course.query.filter_by(id=course_id, is_active=True).first()
    if not item: return failure("Course not found", "NOT_FOUND", 404)
    return success(item.to_dict())

@public_api.get("/announcements")
def announcements():
    query = Announcement.query.filter(Announcement.is_published.is_(True), Announcement.target_audience == "all").order_by(Announcement.created_at.desc())
    return paginate(query, lambda x: x.to_dict())

@public_api.post("/contact")
def contact():
    data = request.get_json(silent=True) or {}
    try:
        msg = ContactMessage(name=clean_text(data.get("name"), "Name", 2, 120), email=valid_email(data.get("email")),
            subject=clean_text(data.get("subject"), "Subject", 3, 160), message=clean_text(data.get("message"), "Message", 10, 4000))
        db.session.add(msg); db.session.commit()
        return success({"id": msg.id}, "Message received", 201)
    except ValueError as exc: return failure(str(exc), "VALIDATION_ERROR", 400)
