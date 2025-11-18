import pytest
from flask_login import login_user

from config import load_user
from .test_config import User, db, setup_db, test_app, client


@pytest.fixture
def test_user(setup_db):
    user = User("email", "username", "password")

    with test_app.app_context():
        db.session.add(user)
        db.session.commit()

    return user

@pytest.fixture
def register_blueprints():
    from accounts.views import accounts_bp
    from songs.views import songs_bp
    from playlists.views import playlists_bp

    test_app.register_blueprint(accounts_bp)
    test_app.register_blueprint(songs_bp)
    test_app.register_blueprint(playlists_bp)

def test_access_by_authenticated_user(client, setup_db, test_user, register_blueprints):
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)

            login_user(test_user)

            response = client.get("/login", follow_redirects=True)

            assert response.status_code == 200
            assert b"You are already logged in" in response.data
            assert b"Welcome" in response.data