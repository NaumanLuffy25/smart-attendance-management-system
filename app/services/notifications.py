from datetime import date

from ..models import Attendance, User


def low_attendance_users(threshold=None):
    from flask import current_app

    threshold = threshold or current_app.config["LOW_ATTENDANCE_THRESHOLD"]
    users = User.query.filter(User.is_active.is_(True), User.role.in_(("student", "employee"))).all()
    today = date.today()
    start = today.replace(day=1)
    flagged = []
    days_elapsed = max(today.day, 1)
    for user in users:
        present = Attendance.query.filter(
            Attendance.user_id == user.id,
            Attendance.date >= start,
            Attendance.date <= today,
            Attendance.status == "present",
        ).count()
        percentage = round((present / days_elapsed) * 100, 1)
        if percentage < threshold:
            flagged.append({"user": user, "percentage": percentage})
    return flagged[:8]
