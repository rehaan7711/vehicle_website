from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from ..models import User, Booking
from .. import db

admin_bp = Blueprint("admin", __name__, template_folder="../templates/admin")


def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not session.get("admin_user_id"):
            return redirect(url_for("admin.login"))
        return view_func(*args, **kwargs)

    return wrapper


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session["admin_user_id"] = user.id
            flash("Logged in successfully.", "success")
            return redirect(url_for("admin.bookings"))
        flash("Invalid credentials.", "danger")

    return render_template("admin/login.html")


@admin_bp.route("/logout")
@login_required
def logout():
    session.pop("admin_user_id", None)
    flash("Logged out.", "info")
    return redirect(url_for("admin.login"))


@admin_bp.route("/bookings")
@login_required
def bookings():
    status = request.args.get("status")
    query = Booking.query.order_by(Booking.created_at.desc())
    if status:
        query = query.filter_by(status=status)
    items = query.limit(200).all()
    return render_template("admin/bookings.html", bookings=items)