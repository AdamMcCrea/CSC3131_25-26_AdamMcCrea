import re

import pytest
from flask import Flask, render_template, abort, request
from flask_login import LoginManager

from config import db, User, app
from security.logger import app_warning_log

# setup for test app
test_app = Flask(__name__, template_folder="../templates")

test_app.config["SECRET_KEY"] = "TEST"
test_app.config["SERVER_NAME"] = "127.0.0.1"
test_app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
test_app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
test_app.config["WTF_CSRF_ENABLED"] = False
test_app.config["TESTING"] = True

# route to raise error used in tests
@test_app.route("/raise_error/<code>")
def raise_error(code):
    abort(int(code))

# custom error messages
@test_app.errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

@test_app.errorhandler(400)
def not_found_error(error):
    return render_template('errors/400.html'), 400

@test_app.errorhandler(401)
def not_found_error(error):
    return render_template('errors/401.html'), 401

@test_app.errorhandler(403)
def not_found_error(error):
    return render_template('errors/403.html'), 403

@test_app.errorhandler(405)
def not_found_error(error):
    return render_template('errors/405.html'), 405

@test_app.errorhandler(408)
def not_found_error(error):
    return render_template('errors/408.html'), 408

@test_app.errorhandler(429)
def not_found_error(error):
    return render_template('errors/429.html'), 429

@test_app.errorhandler(500)
def not_found_error(error):
    return render_template('errors/500.html'), 500

# input validation
@test_app.before_request
def validate_inputs():
    """Validates inputs so they do not include suspicious patterns that could suggest an attack"""

    # defining suspicious patterns
    SUSPICIOUS_PATTERNS = [
        r"<\s*script\b",  # XSS
        r"on\w+=['\"].*?['\"]",  # Inline event handlers
        r"(union|select|insert|delete|update|drop)\s",  # SQLi keywords
        r"(--|;|/\*|\*/)",  # SQL comments
    ]
    SUSPICIOUS_REGEX = re.compile("|".join(SUSPICIOUS_PATTERNS), re.IGNORECASE)

    for key, value in request.form.items():
        if SUSPICIOUS_REGEX.search(str(value)) is not None:
            app_warning_log(f"Malicious input detected in field: {key}")
            abort(400, description=f"Malicious input detected in field '{key}'")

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

