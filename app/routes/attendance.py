from datetime import date

from flask import Blueprint, jsonify, render_template, request

from ..models import Attendance, User, db
from ..services.recognition import find_best_match, liveness_score
from .auth import login_required, roles_required


attendance_bp = Blueprint("attendance", __name__, url_prefix="/attendance")


@attendance_bp.route("/mark")
@login_required
@roles_required("admin", "teacher")
def mark_page():
    users = User.query.filter(User.is_active.is_(True), User.face_signature.isnot(None)).order_by(User.name).all()
    return render_template("attendance/mark.html", users=users)


@attendance_bp.route("/api/mark", methods=["POST"])
@login_required
@roles_required("admin", "teacher")
def mark_api():
    payload = request.get_json(force=True)
    frames = payload.get("frames", [])
    signatures = [frame.get("signature") for frame in frames if frame.get("signature")]
    if len(signatures) < 3:
        return jsonify({"ok": False, "message": "Capture all liveness frames before marking attendance."}), 400

    live_score = liveness_score(signatures)
    if live_score < 0.18:
        return jsonify({"ok": False, "message": "Liveness check failed. Please use a live camera and repeat the challenge."}), 422

    users = User.query.filter(User.is_active.is_(True), User.face_signature.isnot(None)).all()
    match = find_best_match(signatures[-1], users)
    if not match:
        return jsonify({"ok": False, "message": "No registered face matched the capture."}), 404

    user, confidence = match
    if confidence < 0.72:
        return jsonify({"ok": False, "message": "Face confidence is too low. Try again with better lighting."}), 422

    existing = Attendance.query.filter_by(user_id=user.id, date=date.today()).first()
    if existing:
        return jsonify({
            "ok": True,
            "message": f"{user.name} is already marked present today.",
            "user": {"name": user.name, "identifier": user.identifier},
            "confidence": round(confidence * 100, 1),
            "liveness": round(live_score * 100, 1),
        })

    record = Attendance(
        user_id=user.id,
        status="present",
        confidence=confidence,
        liveness_score=live_score,
        method="face+liveness",
    )
    db.session.add(record)
    db.session.commit()
    return jsonify({
        "ok": True,
        "message": f"Attendance marked for {user.name}.",
        "user": {"name": user.name, "identifier": user.identifier, "department": user.department},
        "confidence": round(confidence * 100, 1),
        "liveness": round(live_score * 100, 1),
    })


@attendance_bp.route("/history")
@login_required
def history():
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

    departments = [row[0] for row in db.session.query(User.department).distinct().order_by(User.department).all()]
    records = query.order_by(Attendance.marked_at.desc()).limit(500).all()
    return render_template("attendance/history.html", records=records, departments=departments)
