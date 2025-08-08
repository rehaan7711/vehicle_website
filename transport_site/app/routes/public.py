from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from .. import db
from ..models import Service, Booking, BookingEvent, ContactMessage

public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def home():
    services = Service.query.filter_by(active=True).all()
    return render_template("home.html", services=services)


@public_bp.route("/services")
def services():
    services = Service.query.filter_by(active=True).all()
    return render_template("services.html", services=services)


@public_bp.route("/booking", methods=["GET", "POST"])
def booking():
    if request.method == "POST":
        customer_name = request.form.get("customer_name", "").strip()
        customer_phone = request.form.get("customer_phone", "").strip()
        customer_email = request.form.get("customer_email", "").strip()
        pickup_address = request.form.get("pickup_address", "").strip()
        dropoff_address = request.form.get("dropoff_address", "").strip()
        pickup_date_str = request.form.get("pickup_date", "").strip()
        goods_type = request.form.get("goods_type", "").strip()
        notes = request.form.get("notes", "").strip()
        service_id = request.form.get("service_id")

        if not (customer_name and customer_phone and pickup_address and dropoff_address and pickup_date_str):
            flash("Please fill all required fields.", "danger")
            return redirect(url_for("public.booking"))

        try:
            pickup_date = datetime.fromisoformat(pickup_date_str)
        except ValueError:
            flash("Invalid pickup date/time.", "danger")
            return redirect(url_for("public.booking"))

        booking = Booking(
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=customer_email or None,
            pickup_address=pickup_address,
            dropoff_address=dropoff_address,
            pickup_date=pickup_date,
            goods_type=goods_type or None,
            service_id=int(service_id) if service_id else None,
            notes=notes or None,
        )
        db.session.add(booking)
        db.session.flush()
        db.session.add(BookingEvent(booking_id=booking.id, event_type="created", description="Booking created"))
        db.session.commit()

        return redirect(url_for("public.booking_success", booking_id=booking.id))

    services = Service.query.filter_by(active=True).all()
    return render_template("booking.html", services=services)


@public_bp.route("/booking/success/<int:booking_id>")
def booking_success(booking_id: int):
    return render_template("booking_success.html", booking_id=booking_id)


@public_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not (name and message):
            flash("Please fill your name and message.", "danger")
            return redirect(url_for("public.contact"))

        cm = ContactMessage(name=name, email=email or None, phone=phone or None, subject=subject or None, message=message)
        db.session.add(cm)
        db.session.commit()
        flash("Thanks! We received your message.", "success")
        return redirect(url_for("public.contact"))

    return render_template("contact.html")