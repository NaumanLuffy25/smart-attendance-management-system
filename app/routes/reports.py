from flask import Blueprint, Response, request

from ..models import Attendance, User, db
from ..services.reports import attendance_csv, attendance_pdf
from .auth import login_required, roles_required


reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


@reports_bp.route("/download.<fmt>")
@login_required
@roles_required("admin", "teacher")
def download(fmt):
    records = _filtered_records()
    if fmt == "csv":
        return Response(
            attendance_csv(records),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=attendance_report.csv"},
        )
    if fmt == "pdf":
        return Response(
            attendance_pdf(records),
            mimetype="application/pdf",
            headers={"Content-Disposition": "attachment; filename=attendance_report.pdf"},
        )
    return Response("Unsupported format", status=404)


def _filtered_records():
    q = request.args.get("q", "").strip()
    department = request.args.get("department", "").strip()
    start = request.args.get("start", "").strip()
    end = request.args.get("end", "").strip()
    query = Attendance.query.join(User)
    if q:
        like = f"%{q}%"
        query = query.filter(db.or_(User.name.ilike(like), User.identifier.ilike(like)))
    if department:
        query = query.filter(User.department == department)
    if start:
        query = query.filter(Attendance.date >= start)
    if end:
        query = query.filter(Attendance.date <= end)
    return query.order_by(Attendance.marked_at.desc()).all()
