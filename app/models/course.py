from datetime import datetime, timezone
from app.extensions import db

class Course(db.Model):
    __tablename__ = "courses"
    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(24), unique=True, nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    department = db.Column(db.String(100), nullable=False, index=True)
    credit_hours = db.Column(db.Integer, nullable=False, default=3)
    instructor = db.Column(db.String(120), nullable=False)
    capacity = db.Column(db.Integer, nullable=False, default=40)
    image = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True, index=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    enrollments = db.relationship("Enrollment", back_populates="course", cascade="all, delete-orphan")
    grades = db.relationship("Grade", back_populates="course", cascade="all, delete-orphan")

    def to_dict(self):
        active = sum(1 for e in self.enrollments if e.status == "enrolled")
        return {"id": self.id, "course_code": self.course_code, "title": self.title, "description": self.description,
                "department": self.department, "credit_hours": self.credit_hours, "instructor": self.instructor,
                "capacity": self.capacity, "enrolled_count": active, "image": self.image, "is_active": self.is_active}
