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
    """Allows user to define a new account, validating that the account doesn't already exist, and pushing account
    to DB"""
    from config import User, db  # lazy imports to avoid circular import error

    try:
        # prevents authenticated user accessing registration page, logging if so
        if current_user.is_authenticated:
            flash(
                "You are already logged in, you do not need to access this page",
                category="info",
            )
            app_warning_log("Authenticated user attempted to access registration page")

            return render_template("home.html")

        form = RegistrationForm()

        # ensures user defined email is not already defined in DB
        if form.validate_on_submit():
            if User.query.filter_by(email=form.email.data).first():
                flash("Email is already in use", category="danger")
                app_warning_log(
                    "User attempted to make an account with an existing email",
                    email=form.email.data,
                )
                return render_template("accounts/registration.html", form=form)

            # enforcing a password policy on acccounts, passwords must have 8-15 chars, at least 1 uppercase and
            # lowercase letter, one number, and a special char
            if not strong_password(form.password.data):
                flash(
                    "Password must include: between 8 and 15 characters, at least 1 uppercase letter, at least 1 "
                    "lowercase letter, at least 1 digit and at least 1 special (non-word) character",
                    category="danger",
                )
                app_warning_log(
                    "User attempted to create account with insecure password",
                    email=form.email.data,
                )
                return render_template("accounts/registration.html", form=form)

            # defining new user based on information defined in the registration form
            new_user = User(form.email.data, form.username.data, form.password.data)
            db.session.add(new_user)
            db.session.commit()
            app_info_log("Account created", email=form.email.data)

            return redirect(url_for("accounts.login"))

        return render_template("accounts/registration.html", form=form)

    except Exception as e:
        # logging if an error occurs
        error_logger.error(
            f"An error occurred when registering a user - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@accounts_bp.route("/login", methods=["GET", "POST"])
def login():
    """Logs a user into their account stored in DB, if it exists, and login credentials are correct"""
    from config import User

    try:
        # prevents authenticated user accessing registration page, logging if so
        if current_user.is_authenticated:
            flash(
                "You are already logged in, you do not need to access this page",
                category="info",
            )
            app_warning_log("Authenticated user attempted to access login page")

            return render_template("home.html")

        form = LoginForm()

        # makes sure user account exists in the DB
        if form.validate_on_submit():
            user = User.query.filter(
                or_(
                    User.email == form.email_or_username.data,
                    User.username == form.email_or_username.data,
                )
            ).first()

            # verifying that login credentials are correct
            if user is None or not User.verify_pass(user, form.password.data):
                # logging and notifying user if incorrect
                flash("Invalid Login Credentials, Please Try Again")
                app_warning_log(
                    "Authentication Failed", email=form.email_or_username.data
                )

            else:
                # logging in user if correct
                login_user(user)
                app_info_log("User logged in", email=form.email_or_username.data)
                return redirect("/")

        return render_template("accounts/login.html", form=form)

    except Exception as e:
        # logging errors in code that occur
        error_logger.error(
            f"An error occurred when logging in - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@accounts_bp.route("/logout")
def logout():
    """logs out currently authenticated user, and removes current session song"""
    try:
        app_info_log("User logged out")
        logout_user()
        session.pop("current_song", None)
    except Exception as e:
        # logging errors that occur
        error_logger.error(
            f"An error occurred when logging out - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)

    return render_template("home.html")


def strong_password(password: str) -> bool:
    """checks if the given password is sufficiently strong (is between 8 and 15 chars, has a capital letter, lower case
    letter, number, and special character)"""
    if len(password) < 8 or len(password) > 15:  # Length check
        return False
    if not any(x.isupper() for x in password):  # Checks for a capital letter
        return False
    if not any(x.islower() for x in password):  # Checks for a lowercase letter
        return False
    if not any(x.isdigit() for x in password):  # Number check
        return False
    if not any(
        not x.isdigit() and not x.isalpha() for x in password
    ):  # Checks for a special character
        return False
    return True
