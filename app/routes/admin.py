import json
from pathlib import Path
from uuid import uuid4

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename

from ..forms import ROLES, allowed_image
from ..models import User, db
from .auth import login_required, roles_required


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/users")
@login_required
@roles_required("admin")
def users():
    query = request.args.get("q", "").strip()
    users_query = User.query
    if query:
        like = f"%{query}%"
        users_query = users_query.filter(
            db.or_(
                User.name.ilike(like),
                User.identifier.ilike(like),
                User.department.ilike(like),
                User.email.ilike(like),
            )
        )
    return render_template("admin/users.html", users=users_query.order_by(User.created_at.desc()).all(), query=query)


@admin_bp.route("/users/new", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def new_user():
    if request.method == "POST":
        return _save_user()
    return render_template("admin/user_form.html", user=None, roles=ROLES)


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == "POST":
        return _save_user(user)
    return render_template("admin/user_form.html", user=user, roles=ROLES)


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
@roles_required("admin")
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash("User deleted.", "success")
    return redirect(url_for("admin.users"))


def _save_user(user=None):
    is_new = user is None
    user = user or User()
    user.name = request.form.get("name", "").strip()
    user.identifier = request.form.get("identifier", "").strip()
    user.department = request.form.get("department", "").strip()
    user.role = request.form.get("role", "student")
    user.email = request.form.get("email", "").strip().lower()
    user.is_active = request.form.get("is_active") == "on"
    user.face_signature = request.form.get("face_signature") or user.face_signature

    password = request.form.get("password", "")
    if password:
        user.password_hash = generate_password_hash(password)
    elif is_new:
        user.password_hash = generate_password_hash("Welcome@123")

    image = request.files.get("photo")
    if image and image.filename and allowed_image(image.filename):
        filename = f"{uuid4().hex}_{secure_filename(image.filename)}"
        path = Path(current_app.config["UPLOAD_FOLDER"]) / filename
        image.save(path)
        user.photo_filename = filename

    if not all([user.name, user.identifier, user.department, user.role, user.email, user.password_hash]):
        flash("Please fill all required fields.", "error")
        return render_template("admin/user_form.html", user=user, roles=ROLES)

    if user.role not in ROLES:
        flash("Invalid role selected.", "error")
        return render_template("admin/user_form.html", user=user, roles=ROLES)

    try:
        db.session.add(user)
        db.session.commit()
        flash("User saved successfully.", "success")
        return redirect(url_for("admin.users"))
    except Exception as exc:
        db.session.rollback()
        flash(f"Could not save user: {exc}", "error")
        return render_template("admin/user_form.html", user=user, roles=ROLES)
