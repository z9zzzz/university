from datetime import datetime, timezone
from app.extensions import db

class Complaint(db.Model):
    __tablename__ = "complaints"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    subject = db.Column(db.String(160), nullable=False)
    message = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(40), nullable=False, default="general")
    status = db.Column(db.String(20), nullable=False, default="open", index=True)
    admin_response = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    student = db.relationship("User", back_populates="complaints")

    def to_dict(self):
        return {"id": self.id, "student_id": self.student_id, "student_name": self.student.full_name,
                "subject": self.subject, "message": self.message, "category": self.category, "status": self.status,
                "admin_response": self.admin_response, "created_at": self.created_at.isoformat() if self.created_at else None}
