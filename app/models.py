from datetime import date, datetime

from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    identifier = db.Column(db.String(60), unique=True, nullable=False, index=True)
    department = db.Column(db.String(120), nullable=False, index=True)
    role = db.Column(db.String(30), nullable=False, default="student")
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    photo_filename = db.Column(db.String(255))
    face_signature = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    attendance_records = db.relationship("Attendance", back_populates="user", cascade="all, delete-orphan")


class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    date = db.Column(db.Date, default=date.today, nullable=False, index=True)
    marked_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False, default="present")
    confidence = db.Column(db.Float, nullable=False, default=0)
    liveness_score = db.Column(db.Float, nullable=False, default=0)
    method = db.Column(db.String(40), nullable=False, default="face")
    notes = db.Column(db.String(255))

    user = db.relationship("User", back_populates="attendance_records")

    __table_args__ = (
        db.UniqueConstraint("user_id", "date", name="uq_user_attendance_date"),
    )
