from datetime import timedelta

from ..models import Attendance, User, db


def dashboard_metrics(day):
    total_users = User.query.filter(User.is_active.is_(True), User.role.in_(("student", "employee"))).count()
    present = Attendance.query.filter_by(date=day, status="present").count()
    absent = max(total_users - present, 0)
    percentage = round((present / total_users) * 100, 1) if total_users else 0
    return {
        "total_users": total_users,
        "present": present,
        "absent": absent,
        "percentage": percentage,
    }


def trend_series(start, end):
    rows = (
        db.session.query(Attendance.date, db.func.count(Attendance.id))
        .filter(Attendance.date >= start, Attendance.date <= end)
        .group_by(Attendance.date)
        .all()
    )
    counts = {row[0]: row[1] for row in rows}
    labels = []
    values = []
    cursor = start
    while cursor <= end:
        labels.append(cursor.strftime("%d %b"))
        values.append(counts.get(cursor, 0))
        cursor += timedelta(days=1)
    return {"labels": labels, "values": values}
