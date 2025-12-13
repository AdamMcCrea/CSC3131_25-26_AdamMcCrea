import pytest
from flask import Flask, render_template
from flask_login import LoginManager

from config import db, User

# setup for test app
test_app = Flask(__name__, template_folder="../templates")

test_app.config["SECRET_KEY"] = "TEST"
test_app.config["SERVER_NAME"] = "127.0.0.1"
test_app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
test_app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
test_app.config["WTF_CSRF_ENABLED"] = False
test_app.config["TESTING"] = True


login_manager = LoginManager()
login_manager.init_app(test_app)
login_manager.login_view = "accounts.login"

@login_manager.user_loader
def load_user(user_email: str):
    """loads test user from test db"""

    return User.query.get(str(user_email))


# setting up initialising app and registering blueprints
db.init_app(test_app)

from accounts.views import accounts_bp
from songs.views import songs_bp
from playlists.views import playlists_bp

test_app.register_blueprint(accounts_bp)
test_app.register_blueprint(songs_bp)
test_app.register_blueprint(playlists_bp)

@test_app.route("/")
def home():
    """test route for home page"""
    return render_template("home.html")

@pytest.fixture(autouse=True)
def app():
    """pytest fixture automatically used for all pytests, resets db and session and yields test app so requests can be
    made"""

    with test_app.app_context():
        db.drop_all()
        db.create_all()

        yield test_app

        db.session.remove()
        db.drop_all()

@pytest.fixture(autouse=True)
def client():
    """yields test client so requests can be made"""
    return test_app.test_client()

