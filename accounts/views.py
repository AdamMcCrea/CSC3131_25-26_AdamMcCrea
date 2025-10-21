from flask import Blueprint, flash, render_template, session
from flask_login import current_user, login_user, logout_user
from socks import method
from sqlalchemy import or_

from accounts.forms import RegistrationForm, LoginForm
from config import User, db

accounts_bp = Blueprint("accounts", __name__, template_folder="templates")

@accounts_bp.route("/registration", methods=["GET", "POST"])
def registration():

    if current_user.is_authenticated:
        flash("You are already logged in, you do not need to access this page",
            category="info")

        return render_template("home.html")


    form = RegistrationForm()

    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash("Email is already in use", category="danger")
            return render_template("accounts/registration.html", form=form)

        new_user = User(form.email.data, form.username.data, form.password.data)
        db.session.add(new_user)
        db.session.commit()

        return render_template("accounts/login.html")

    return render_template("accounts/registration.html", form=form)



@accounts_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        flash("You are already logged in, you do not need to access this page",
              category="info")

        return render_template("home.html")

    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter(or_(User.email == form.email_or_username.data,
                                     User.username == form.email_or_username.data)).first()

        print(user.email)
        print(user.username)

        if user is None or not User.verify_pass(user, form.password.data):
            flash("Invalid Login Credentials, Please Try Again")


        else:
            login_user(user)
            return render_template("home.html")

    return render_template("accounts/login.html", form=form)

@accounts_bp.route("/logout")
def logout():
    logout_user()
    session.pop("current_song", None)
    return render_template("home.html")
