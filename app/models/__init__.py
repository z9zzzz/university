from app.extensions import db, login_manager
from app.models.user import User
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.grade import Grade
from app.models.complaint import Complaint
from app.models.announcement import Announcement
from app.models.contact_message import ContactMessage

@login_manager.user_loader
def load_user(user_id: str):
    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None

__all__ = ["db", "User", "Course", "Enrollment", "Grade", "Complaint", "Announcement", "ContactMessage"]
