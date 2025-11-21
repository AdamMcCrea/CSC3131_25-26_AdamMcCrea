from flask import Blueprint, flash, render_template, session, url_for
from flask import abort, request
from flask_login import current_user, login_user, logout_user
from sqlalchemy import or_
from werkzeug.utils import redirect

from accounts.forms import RegistrationForm, LoginForm
from security.logger import app_warning_log, app_info_log, error_logger

accounts_bp = Blueprint("accounts", __name__, template_folder="templates")


@accounts_bp.route("/registration", methods=["GET", "POST"])
def registration():
    from config import User, db

    try:
        if current_user.is_authenticated:
            flash(
                "You are already logged in, you do not need to access this page",
                category="info",
            )
            app_warning_log("Authenticated user attempted to access registration page")

            return render_template("home.html")

        form = RegistrationForm()

        if form.validate_on_submit():
            if User.query.filter_by(email=form.email.data).first():
                flash("Email is already in use", category="danger")
                app_warning_log(
                    "User attempted to make an account with an existing email",
                    email=form.email.data,
                )
                return render_template("accounts/registration.html", form=form)

            new_user = User(form.email.data, form.username.data, form.password.data)
            db.session.add(new_user)
            db.session.commit()
            app_info_log("Account created", email=form.email.data)

            return redirect(url_for("accounts.login"))

        return render_template("accounts/registration.html", form=form)

    except Exception as e:
        error_logger.error(
            f"An error occurred when registering a user - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@accounts_bp.route("/login", methods=["GET", "POST"])
def login():
    from config import User

    try:
        if current_user.is_authenticated:
            flash(
                "You are already logged in, you do not need to access this page",
                category="info",
            )
            app_warning_log("Authenticated user attempted to access login page")

            return render_template("home.html")

        form = LoginForm()

        if form.validate_on_submit():
            user = User.query.filter(
                or_(
                    User.email == form.email_or_username.data,
                    User.username == form.email_or_username.data,
                )
            ).first()

            if user is None or not User.verify_pass(user, form.password.data):
                flash("Invalid Login Credentials, Please Try Again")
                app_warning_log(
                    "Authentication Failed", email=form.email_or_username.data
                )

            else:
                login_user(user)
                app_info_log("User logged in", email=form.email_or_username.data)
                return redirect("/")

        return render_template("accounts/login.html", form=form)

    except Exception as e:
        error_logger.error(
            f"An error occurred when logging in - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@accounts_bp.route("/logout")
def logout():
    try:
        app_info_log("User logged out")
        logout_user()
        session.pop("current_song", None)
    except Exception as e:
        error_logger.error(
            f"An error occurred when logging out - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)

    return render_template("home.html")
