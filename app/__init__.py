import os
from pathlib import Path

from flask import Flask
from werkzeug.security import generate_password_hash

from .models import db, User


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    instance_path = Path(app.instance_path)
    upload_path = instance_path / "uploads"
    instance_path.mkdir(parents=True, exist_ok=True)
    upload_path.mkdir(parents=True, exist_ok=True)

    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-secret-change-me"),
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///attendance.db"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        UPLOAD_FOLDER=str(upload_path),
        MAX_CONTENT_LENGTH=8 * 1024 * 1024,
        LOW_ATTENDANCE_THRESHOLD=float(os.getenv("LOW_ATTENDANCE_THRESHOLD", "75")),
    )

    db.init_app(app)

    from .routes.auth import auth_bp
    from .routes.dashboard import dashboard_bp
    from .routes.admin import admin_bp
    from .routes.attendance import attendance_bp
    from .routes.reports import reports_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(reports_bp)

    with app.app_context():
        db.create_all()
        _seed_admin()

    return app


def _seed_admin():
    email = os.getenv("ADMIN_EMAIL", "admin@example.com").lower()
    password = os.getenv("ADMIN_PASSWORD", "ChangeMe123!")
    existing = User.query.filter_by(email=email).first()
    if existing:
        return

    admin = User(
        name="System Administrator",
        identifier="ADMIN-001",
        department="Administration",
        role="admin",
        email=email,
        password_hash=generate_password_hash(password),
        is_active=True,
    )
    db.session.add(admin)
    db.session.commit()
