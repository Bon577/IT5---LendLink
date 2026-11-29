
from flask import flash, redirect, render_template, url_for
from flask_login import current_user, login_user, logout_user
from sqlalchemy import select

from app.auth import auth
from app.auth.forms import LoginForm, RegistrationForm
from app.extensions import db
from app.models import BorrowerProfile, User


@auth.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    form = LoginForm()

    if form.validate_on_submit():
        email = form.email.data.strip().lower()

        user = db.session.execute(
            select(User).where(User.email == email)
        ).scalar_one_or_none()

        if user is None or not user.check_password(form.password.data):
            flash("Invalid email or password.", "danger")
            return render_template("auth/login.html", form=form)

        if not user.is_active:
            flash("This account is inactive. Contact the administrator.", "danger")
            return render_template("auth/login.html", form=form)

        login_user(user)
        flash("You have logged in successfully.", "success")
        return redirect(url_for("index"))

    return render_template("auth/login.html", form=form)


@auth.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    form = RegistrationForm()

    if form.validate_on_submit():
        email = form.email.data.strip().lower()

        existing_user = db.session.execute(
            select(User).where(User.email == email)
        ).scalar_one_or_none()

        if existing_user is not None:
            form.email.errors.append("An account with this email already exists.")
            return render_template("auth/register.html", form=form)

        user = User(
            email=email,
            role=User.ROLE_BORROWER,
        )
        user.set_password(form.password.data)

        profile = BorrowerProfile(
            first_name=form.first_name.data.strip(),
            last_name=form.last_name.data.strip(),
            phone=form.phone.data.strip() or None,
            address=form.address.data.strip() or None,
            user=user,
        )

        try:
            db.session.add(user)
            db.session.add(profile)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        flash("Your account has been created. You can now log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form)


@auth.route("/logout", methods=["POST"])
def logout():
    if current_user.is_authenticated:
        logout_user()
        flash("You have logged out.", "success")

    return redirect(url_for("auth.login"))
