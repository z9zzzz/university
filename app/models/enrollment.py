from datetime import datetime, timezone
from app.extensions import db

class Enrollment(db.Model):
    __tablename__ = "enrollments"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    enrollment_date = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="enrolled", index=True)
    student = db.relationship("User", back_populates="enrollments")
    course = db.relationship("Course", back_populates="enrollments")
    __table_args__ = (db.UniqueConstraint("student_id", "course_id", name="uq_enrollment_student_course"),)

    def to_dict(self):
        return {"id": self.id, "student_id": self.student_id, "course_id": self.course_id,
                "course": self.course.to_dict() if self.course else None, "status": self.status,
                "enrollment_date": self.enrollment_date.isoformat() if self.enrollment_date else None}
