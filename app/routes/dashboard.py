from datetime import date, timedelta

from flask import Blueprint, render_template

from ..models import Attendance, User, db
from ..services.analytics import dashboard_metrics, trend_series
from ..services.notifications import low_attendance_users
from .auth import login_required


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
def index():
    today = date.today()
    metrics = dashboard_metrics(today)
    trends = trend_series(today - timedelta(days=13), today)
    low_users = low_attendance_users()
    recent = (
        Attendance.query.join(User)
        .order_by(Attendance.marked_at.desc())
        .limit(8)
        .all()
    )
    departments = (
        db.session.query(User.department, db.func.count(User.id))
        .filter(User.is_active.is_(True))
        .group_by(User.department)
        .all()
    )
    return render_template(
        "dashboard.html",
        metrics=metrics,
        trends=trends,
        low_users=low_users,
        recent=recent,
        departments=departments,
    )
