from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db

class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(254), unique=True, nullable=False, index=True)
    student_id = db.Column(db.String(40), unique=True, nullable=True, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student", index=True)
    department = db.Column(db.String(100), nullable=True)
    academic_year = db.Column(db.String(30), nullable=True)
    phone = db.Column(db.String(32), nullable=True)
    profile_image = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    enrollments = db.relationship("Enrollment", back_populates="student", cascade="all, delete-orphan")
    grades = db.relationship("Grade", back_populates="student", cascade="all, delete-orphan")
    complaints = db.relationship("Complaint", back_populates="student", cascade="all, delete-orphan")
    announcements = db.relationship("Announcement", back_populates="author")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    def to_dict(self, include_private: bool = False) -> dict:
        result = {"id": self.id, "full_name": self.full_name, "email": self.email, "role": self.role,
                  "department": self.department, "academic_year": self.academic_year, "profile_image": self.profile_image}
        if include_private:
            result.update({"student_id": self.student_id, "phone": self.phone, "is_active": self.is_active,
                           "created_at": self.created_at.isoformat() if self.created_at else None})
        return result
