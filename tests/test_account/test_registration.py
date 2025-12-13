import logging
import pytest
from flask_login import login_user

from accounts.forms import RegistrationForm
from config import User, db
from tests.test_config import test_app, app, client

@pytest.fixture(autouse=True)
def no_file_logging(monkeypatch):
    """patches loggers so they do not actually write to logger files"""
    for logger_name in ["app_logger", "err_logger", "crit_logger"]:
        logger = logging.getLogger(logger_name)
        logger.handlers = []

@pytest.fixture
def test_user():
    """Adds test user to test DB"""
    user = User("email@email.com", "username", "password")

    with test_app.app_context():
        db.session.add(user)
        db.session.commit()

    return user

def test_access_by_authenticated_user(app, client, test_user):
    """tests that authenticated user cannot access login page"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)

            login_user(test_user)

            response = client.get("/registration", follow_redirects=True)

            assert response.status_code == 200
            assert b"You are already logged in" in response.data
            assert b"Welcome" in response.data # checking if redirected to home page

def test_existing_email(app, client, test_user):
    """tests that user cannot create a new account with an already existing email"""
    data = {
        "email": "email@email.com", # same as test_user
        "username": "user",
        "password": "password",
        "confirm_password": "password"
    }
    with test_app.app_context():
        with test_app.test_request_context():

            response = client.post("/registration", data=data, follow_redirects=True)

            assert response.status_code == 200
            assert b"Registration" in response.data

def test_bad_password(app, client):
    """tests that accounts cannot be created with insecure passwords"""
    data = {
        "email": "email@email.com",
        "username": "user",
        "password": "password",
        "confirm_password": "password"
    }
    with test_app.app_context():
        with test_app.test_request_context():
            response = client.post("/registration", data=data, follow_redirects=True)

            assert response.status_code == 200
            assert b"Password must include" in response.data
            assert not User.query.filter_by(email="email@email.com").first()

def test_password_encryption(app, client):
    """tests that user passwords are encrypted when their account is created"""
    data = {
        "email": "email@email.com",
        "username": "user",
        "password": "Password#1",
        "confirm_password": "Password#1"
    }
    with test_app.app_context():
        with test_app.test_request_context():
            response = client.post("/registration", data=data, follow_redirects=True)

            assert response.status_code == 200
            assert User.query.filter_by(email="email@email.com").first()
            user = User.query.filter_by(email="email@email.com").first()
            assert user.password != "Password#1"

def test_successful_registration(app, client):
    """tests that account registration is successful with valid credentials"""
    data = {
        "email": "email@email.com",
        "username": "user",
        "password": "Password#1",
        "confirm_password": "Password#1"
    }
    with test_app.app_context():
        with test_app.test_request_context():
            response = client.post("/registration", data=data, follow_redirects=True)

            assert response.status_code == 200
            assert b"Login" in response.data
            assert User.query.filter_by(email="email@email.com").first()

def test_registration_form_bad_passwords():
    """tests that registration fails when password fields mismatch"""
    form = RegistrationForm(data = {
        "email": "email@email.com",
        "username": "username",
        "password": "password",
        "confirm_password": "bad_password"
    })

    assert not form.validate()
    assert "Both passwords must be equal!" in form.confirm_password.errors

def test_registration_form_success():
    """tests that registration form validates with valid data"""
    form = RegistrationForm(data={
        "email": "email@email.com",
        "username": "username",
        "password": "password",
        "confirm_password": "password"
    })

    assert form.validate()

def test_registration_form_bad_email():
    """tests that registration form fails if an email is not given"""
    form = RegistrationForm(data={
        "email": "not an email",
        "username": "username",
        "password": "password",
        "confirm_password": "password"
    })

    assert not form.validate()
    assert "Email must be valid" in form.email.errors

