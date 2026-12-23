from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user, login_required, logout_user
from app.extensions import db
from app.models import User
from app.utils.validators import clean_text, valid_email

auth_bp = Blueprint("auth", __name__)

@auth_bp.get("/login")
def login_page():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard") if current_user.role == "admin" else url_for("student.dashboard"))
    return render_template("auth/login.html", title="Sign in")

@auth_bp.get("/register")
def register_page():
    return render_template("auth/register.html", title="Create student account")

@auth_bp.get("/forgot-password")
def forgot_page():
    return render_template("auth/forgot.html", title="Reset password")

@auth_bp.get("/logout")
@login_required
def logout_get():
    return redirect(url_for("student.dashboard"))

@auth_bp.post("/logout")
@login_required
def logout_page():
    logout_user()
    flash("You have been signed out.", "success")
    return redirect(url_for("main.home"))

@auth_bp.get("/change-password")
@login_required
def change_password_page():
    return render_template("student/change_password.html", title="Change password")

@auth_bp.post("/forgot-password")
def forgot_post():
    email = request.form.get("email", "").strip().lower()
    # The local build does not send email and deliberately avoids account enumeration.
    flash("For a local password reset, contact your administrator to run the flask reset-password command. Email delivery is not configured.", "info")
    return redirect(url_for("auth.forgot_page"))

@auth_bp.get("/about")
def about():
    return render_template("about.html", title="About Northstar University")

@auth_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        from app.models import ContactMessage
        try:
            m = ContactMessage(name=clean_text(request.form.get("name"), "Name", 2, 120),
                email=valid_email(request.form.get("email")), subject=clean_text(request.form.get("subject"), "Subject", 3, 160),
                message=clean_text(request.form.get("message"), "Message", 10, 4000))
            db.session.add(m); db.session.commit()
            flash("Thank you. Your message has been received.", "success")
            return redirect(url_for("auth.contact"))
        except ValueError as exc:
            flash(str(exc), "error")
    return render_template("contact.html", title="Contact us")
