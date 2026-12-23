from datetime import datetime, timezone
from app.extensions import db

class Grade(db.Model):
    __tablename__ = "grades"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    grade_value = db.Column(db.Float, nullable=False)
    letter_grade = db.Column(db.String(3), nullable=False)
    semester = db.Column(db.String(30), nullable=False)
    academic_year = db.Column(db.String(20), nullable=False)
    comments = db.Column(db.Text, nullable=False, default="")
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    student = db.relationship("User", back_populates="grades")
    course = db.relationship("Course", back_populates="grades")
    __table_args__ = (db.UniqueConstraint("student_id", "course_id", "semester", "academic_year", name="uq_grade_term"),)

    def to_dict(self):
        return {"id": self.id, "student_id": self.student_id, "student_name": self.student.full_name,
                "course_id": self.course_id, "course_code": self.course.course_code, "course_title": self.course.title,
                "grade_value": self.grade_value, "letter_grade": self.letter_grade, "semester": self.semester,
                "academic_year": self.academic_year, "comments": self.comments}
