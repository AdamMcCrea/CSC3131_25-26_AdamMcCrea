import pytest
from flask_login import login_user, current_user

from tests.test_config import test_app, client, app
from config import db, User



@pytest.fixture
def test_user():
    user = User("email", "username", "password")

    with test_app.app_context():
        db.session.add(user)
        db.session.commit()

    return user


def test_access_by_authenticated_user(app, client, test_user):
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)

            login_user(test_user)

            response = client.get("/login", follow_redirects=True)

            assert response.status_code == 200
            assert b"You are already logged in" in response.data
            assert b"Welcome" in response.data # checking if redirected to home page

def test_invalid_login(app, client, test_user):
    data = {
        "email_or_username": "email",
        "password": "wrongpassword"
    }

    response = client.post("/login", data=data, follow_redirects=True)

    assert response.status_code == 200
    assert b"Invalid Login Credentials" in response.data
    assert b"Login" in response.data

def test_successful_login_username(app, client, test_user):
    data = {
        "email_or_username": "username",
        "password": "password"
    }
    test_email = "email"
    with client:
        response = client.post("/login", data=data, follow_redirects=True)

        assert response.status_code == 200
        assert b"Welcome" in response.data # checking if redirected to home page
        assert current_user.email == test_email

def test_successful_login_email(app, client, test_user):
    data = {
        "email_or_username": "email",
        "password": "password"
    }
    test_email = "email"
    with client:
        response = client.post("/login", data=data, follow_redirects=True)
        assert response.status_code == 200
        assert b"Welcome" in response.data # checking if redirected to home page
        assert current_user.email == test_email