from datetime import datetime, timezone
from app.extensions import db

class Announcement(db.Model):
    __tablename__ = "announcements"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    target_audience = db.Column(db.String(30), nullable=False, default="all")
    is_published = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    author = db.relationship("User", back_populates="announcements")

    def to_dict(self):
        return {"id": self.id, "title": self.title, "content": self.content, "author_id": self.author_id,
                "author_name": self.author.full_name if self.author else "University Office",
                "target_audience": self.target_audience, "is_published": self.is_published,
                "created_at": self.created_at.isoformat() if self.created_at else None}
