import os
import random
import re
import subprocess
from http.client import HTTPException

import click
import hvac
import requests  # type: ignore
from azure.storage.blob import BlobServiceClient
from dotenv import load_dotenv
from flask import Flask, render_template, request, abort
from flask_bcrypt import Bcrypt
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_login import LoginManager, UserMixin
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_talisman import Talisman
from opentelemetry import trace, metrics
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.prometheus import PrometheusMetricReader
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from prometheus_client import make_wsgi_app
from sqlalchemy import create_engine
from werkzeug.middleware.dispatcher import DispatcherMiddleware

from accounts.views import accounts_bp
from playlists.views import playlists_bp
from security.logger import error_logger, critical_logger, app_warning_log
from songs.views import songs_bp

app = Flask(__name__, template_folder="./templates")

# TODO
# Build dashboard for metrics and traces once CD set up
# Add alerts once CD set up
# Add reports for tests
# store reports for tests using tool

# extend observability - automate collection in CI/CD if needed

# setting up tracing, collects traces using OpenTelemetry, then send it to tempo
tracer = TracerProvider()
trace.set_tracer_provider(tracer)
otlp_exporter = OTLPSpanExporter(endpoint="tempo:4317", insecure=True)
span_processor = BatchSpanProcessor(otlp_exporter)
tracer.add_span_processor(span_processor)

# setting up prometheus metrics using a prometheus metrics reader, and making sidecar app to track metrics
metric_reader = PrometheusMetricReader()
meter_provider = MeterProvider(metric_readers=[metric_reader])
metrics.set_meter_provider(meter_provider)

metrics_app = make_wsgi_app()

# this prevents metrics app overtaking normal flask app, metrics now shown at /metrics
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": metrics_app})  # type: ignore

# instrumenting app so traces are automatically collected
flask_instrumentor = FlaskInstrumentor()
flask_instrumentor.instrument_app(app)
external_instrumentor = RequestsInstrumentor()
external_instrumentor.instrument()


def get_secret(key, path="that-record", mount_point="secret"):
    """gets secret values from hashicorp vault, so we only get individual data we need"""
    secret = vault.secrets.kv.v2.read_secret_version(path=path, mount_point=mount_point)
    return secret["data"]["data"].get(key)


# tries to get secret info from vault, if docker compose is active
try:
    # Defining secrets vault to securely store secret values, interfacing with vault tool
    vault = hvac.Client(url="http://vault:8200", token="root")

    app.config["SECRET_KEY"] = get_secret("SECRET_KEY")
    app.config["SERVER_NAME"] = get_secret("SERVER_NAME")

    # DB config and account info
    app.config["SQLALCHEMY_DATABASE_URI"] = get_secret("SQLALCHEMY_DATABASE_URI")
    app.config["DB_USER"] = get_secret("DB_USER")
    app.config["DB_PASS"] = get_secret("DB_PASS")
    app.config["DB_HOST"] = get_secret("DB_HOST")
    app.config["DB_PORT"] = get_secret("DB_PORT")
    app.config["DB_NAME"] = get_secret("DB_NAME")
# If vault cannot be accessed (docker compose inactive), using .env file or github secrets
except (
    Exception
):
    # Building absolute file path for .env file
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    dotenv_path = os.path.join(BASE_DIR, "secrets.env")
    # Loading .env file if vault fails
    load_dotenv(dotenv_path)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
    app.config["SERVER_NAME"] = os.getenv("SERVER_NAME")

    # DB config and account info

    # avoiding error in pre commit hooks by not setting database URI when .env does not exist
    if os.getenv("SQLALCHEMY_DATABASE_URI") is not None:
        app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("SQLALCHEMY_DATABASE_URI")
    app.config["DB_USER"] = os.getenv("DB_USER")
    app.config["DB_PASS"] = os.getenv("DB_PASS")
    app.config["DB_HOST"] = os.getenv("DB_HOST")
    app.config["DB_PORT"] = os.getenv("DB_PORT")
    app.config["DB_NAME"] = os.getenv("DB_NAME")

# Fallback in case secrets not set by either vault or .env file
db_uri = app.config.get("SQLALCHEMY_DATABASE_URI")
if not db_uri:
    app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://avnadmin:AVNS_-epCjblUpmgvSMG_nqt@that-record-adampatchettmccrea-615a.e.aivencloud.com:16458/defaultdb"

# setting up login manager to track current_user
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "accounts.login"

# connecting to azure blob storage for static files:
storage = BlobServiceClient(
    account_url="https://that-record.blob.core.windows.net/",
    credential="sp=r&st=2025-11-13T09:58:43Z&se=2025-11-13T18:13:43Z&spr=https&sv=2024-11-04&sr=c&sig=yJzrhZf0U%2BEC5C"
    "bjUJ%2Ff7LwXJoW7tuyj6YTJBWKUbt4%3D",
)

# setting up instrumentor on db to collect traces of DB queries:
db_engine = create_engine(app.config["SQLALCHEMY_DATABASE_URI"])
db_instrumentor = SQLAlchemyInstrumentor()
db_instrumentor.instrument(engine=db_engine)

# initialising db and migrating, so db tables defined below are created
db = SQLAlchemy(
    engine_options={"pool_pre_ping": True}
)  # engine options parameter prevents 'server has gone away' errors
db.init_app(app)
migrate = Migrate(app, db)

bcrypt = Bcrypt()

# defining Content Security Policy and talisman to control what can be loaded and add security headers
csp = {
    "default-src": "'self'",
    "style-src": [
        "'self'",
        "https://cdn.jsdelivr.net",
        "https://fonts.googleapis.com",
        "https://cdnjs.cloudflare.com",
        "'unsafe-inline'",
    ],
    "script-src": [
        "'self'",
        "https://cdn.jsdelivr.net",
        "'unsafe-inline'",
    ],
    "font-src": [
        "https://fonts.gstatic.com",
        "https://cdnjs.cloudflare.com",
    ],
    "img-src": [
        "'self'",
        "data:",
        "https://thatrecord.blob.core.windows.net",
    ],
    "media-src": [
        "'self'",
        "https://thatrecord.blob.core.windows.net",
    ],
}
talisman = Talisman(app, content_security_policy=csp, force_https=False)


class User(db.Model, UserMixin):  # type: ignore
    """User class, stores account information and assigned playlists, user email is used as PK"""

    email = db.Column(db.String(100), primary_key=True, nullable=False)
    username = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(120), nullable=False)

    playlists = db.relationship("Playlist", back_populates="user")

    def __init__(self, email, username, password):
        self.email = email
        self.username = username
        self.password = bcrypt.generate_password_hash(password=password).decode(
            "utf-8"
        )  # encrypts user password

    # overriding usermixin by using email as id
    def get_id(self):
        return self.email

    def verify_pass(self, given_password):
        """verifies inputted password matches user password"""
        return bcrypt.check_password_hash(
            self.password, given_password
        )  # hashes given password to compare to stored password


@login_manager.user_loader
def load_user(user_email: str):
    """loads user to login manager so they are authenticated"""
    return User.query.get(str(user_email))


# Rendering HTML templates for common error messages, logging that errors occurred
@app.errorhandler(404)
def not_found_error(error: HTTPException) -> tuple:
    error_logger.error("A 404 error occurred")
    return render_template("errors/404.html"), 404


@app.errorhandler(400)
def bad_request_error(error: HTTPException) -> tuple:
    app_warning_log("A bad request error occurred")
    return render_template("errors/400.html"), 400


@app.errorhandler(401)
def unauthorised_error(error: HTTPException) -> tuple:
    app_warning_log("An unauthorised error occurred")
    return render_template("errors/401.html"), 401


@app.errorhandler(403)
def forbidden_error(error: HTTPException) -> tuple:
    app_warning_log("A forbidden request error occurred")
    return render_template("errors/403.html"), 403


@app.errorhandler(405)
def method_not_allowed_error(error: HTTPException) -> tuple:
    app_warning_log("A method not allowed error occurred")
    return render_template("errors/405.html"), 405


@app.errorhandler(408)
def timeout_error(error: HTTPException) -> tuple:
    app_warning_log("A timeout occurred")
    return render_template("errors/408.html"), 408


@app.errorhandler(429)
def too_many_requests_error(error: HTTPException) -> tuple:
    app_warning_log("Too many requests occurred")
    return render_template("errors/429.html"), 429


@app.errorhandler(500)
def internal_server_error(error: HTTPException) -> tuple:
    # no logging needed here, every function logs a 500 error if it occurs
    return render_template("errors/500.html"), 500


@app.before_request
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


class Song(db.Model):  # type: ignore
    """Song class, stores information about each song, with a string path to the file for song cover and audio, so it
    can be displayed and played, uses id as PK"""

    id = db.Column(db.Integer, primary_key=True, nullable=False)
    title = db.Column(db.String(100), nullable=False, unique=True)
    artist = db.Column(db.String(100), nullable=False)
    meaning = db.Column(db.String(1000), nullable=True)
    image = db.Column(
        db.String(1000), nullable=True
    )  # path to image will be very large because of shared storage urls
    song = db.Column(
        db.String(1000), nullable=False
    )  # path to song will be very large because of shared storage urls
    genre = db.Column(db.String(100), nullable=True)

    # many to many relationship between playlist and song tables
    playlists = db.relationship(
        "Playlist", secondary="playlist_songs", back_populates="stored_songs"
    )

    def get_all_ids(self):
        ids = [row.id for row in Song.query.all()]
        return ids

    def __init__(self, title, artist, meaning, image, song, genre):
        """creates new song with inputted information and randomised id"""
        existing_ids = Song.get_all_ids(self)
        # randomly generates new song id iteratively, until one is found that does not already exist
        id = random.randint(100000, 999999)
        while id in existing_ids:
            id = random.randint(100000, 999999)

        self.id = id
        self.title = title
        self.artist = artist
        self.meaning = meaning
        self.image = image
        self.song = song
        self.genre = genre


class Playlist(db.Model):  # type: ignore
    """Playlist class, stores information about playlist and the email of the user as FK,
    it is assigned to, uses ID as PK"""

    id = db.Column(db.Integer, primary_key=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    # one to many relationship between user and playlist tables
    user_email = db.Column(db.String(100), db.ForeignKey("user.email"), nullable=False)

    user = db.relationship("User", back_populates="playlists")

    # many to many relationship between song and playlist tables
    stored_songs = db.relationship(
        "Song", secondary="playlist_songs", back_populates="playlists"
    )

    def get_all_ids(self):
        ids = [row.id for row in Playlist.query.all()]
        return ids

    def __init__(self, name, user_email):
        """creates new playlist with inputted information and randomised id"""
        existing_ids = Playlist.get_all_ids(self)
        # iteratively generates a new id until one is found that does not already exist in db
        id = random.randint(100000, 999999)
        while id in existing_ids:
            id = random.randint(100000, 999999)

        self.id = id
        self.name = name
        self.user_email = user_email


# linking table between Playlist and Song for one to many relationship
playlist_songs = db.Table(
    "playlist_songs",
    db.Column(
        "playlist_id", db.Integer, db.ForeignKey("playlist.id"), primary_key=True
    ),
    db.Column("song_id", db.Integer, db.ForeignKey("song.id"), primary_key=True),
    db.Column("position", db.Integer),
)

# Setting rate limiter
limiter = Limiter(key_func=get_remote_address, default_limits=["500 per minute"])
limiter.init_app(app)

# blueprint registering

app.register_blueprint(accounts_bp)
app.register_blueprint(songs_bp)
app.register_blueprint(playlists_bp)


@app.cli.command(name="seed")
def seed():
    """seeds db by removing all current contents and adding all songs back to DB, removes user accounts and playlists"""

    click.echo(">>> Seed Started")

    with app.app_context():
        db.drop_all()
        db.create_all()

        click.echo(">>> DB rebuilt")

        # add songs to db
        try:
            WHATEVER_I_PLEASE = Song(
                "WHATEVER I PLEASE",
                "Chris Wolverine Matthew",
                "A Braggadocios rap about taking everything life has to offer in order to "
                "live well, often by force",
                "https://thatrecord.blob.core.windows.net/static/covers/Whatever%20I%20please%20cover.jpeg?si=that"
                "-record-song-access&sv=2024-11-04&sr=b&sig=eanvQI%2FnFIMUN4fFjeusY0WzjxfBq85FNX6kKrMmzZA%3D",
                "https://thatrecord.blob.core.windows.net/static/songs/Chris%20Wolverine%20Matthew%20-%20WHATEVER%"
                "20I%20PLEASE.mp3?si=that-record-song-access&sv=2024-11-04&sr=b&sig=vFKja%2FQl8HDtdb7ew7oC6%2FTB%2F2AHi"
                "xF4CEIWlMZ1P%2FM%3D",
                "Hip Hop",
            )

            next_stop_planet_earth = Song(
                "Next Stop Planet Earth",
                "Dirk Dehler",
                "A sci-fi instrumental that inhibits feelings of space travel",
                "https://thatrecord.blob.core.windows.net/static/covers/Next%20Stop%20Planet%20Earth%20Cover.jpeg"
                "?si=that-record-song-access&sv=2024-11-04&sr=b&sig=l%2FrcqOYn0PaZblcfZo7YYt3YP9Uyxc4TeYBMRN82IoE%3D",
                "https://thatrecord.blob.core.windows.net/static/songs/Dirk%20Dehler%20-%20Next%20Stop%20Planet%20"
                "Earth.mp3?si=that-record-song-access&sv=2024-11-04&sr=b&sig=Zh8nxZx9h02n7Wbxwzi1UuUSnaAlkAjPIEAPBA%2Fi"
                "Z%2F4%3D",
                "Electronic",
            )

            bring_dat = Song(
                "Bring Dat",
                "Ketsa",
                "",
                "",
                "https://thatrecord.blob.core.windows.net/static/songs/Ketsa%20-%20Bring%20Dat.mp3?si=that-record-"
                "song-access&sv=2024-11-04&sr=b&sig=wlojrkWtwD4nz8cPubQFRQHHWU6JWB8iqoj8ngMZdVw%3D",
                "Hip Hop",
            )

            raboday_savon = Song(
                "Raboday Savon lave",
                "Kreyol Mizik",
                "",
                "https://thatrecord.blob.core.windows.net/static/covers/Raboday%20Savon%20lane%20cover.jpg?si=tha"
                "t-record-song-access&sv=2024-11-04&sr=b&sig=u8vOKTBq2bi9EVGKZmnDUS4YNi%2FSNqQArtX6j76og%2FQ%3D",
                "https://thatrecord.blob.core.windows.net/static/songs/Kreyol%20Mizik%20-%20Raboday%20Savon%20lave"
                ".mp3?si=that-record-song-access&sv=2024-11-04&sr=b&sig=R6vVeey1MsheQhpVUan3M0DH65%2FTBUiiJ02S983lL"
                "WY%3D",
                "Electronic",
            )

            no_kings_royal_slaps = Song(
                "No Kings Royal Slaps",
                "LOPKERJO",
                "A satirical rock song mocking Donald Trump's alleged 'authoritarian' policies, "
                "with references to the no kings protests in NYC",
                "https://thatrecord.blob.core.windows.net/static/covers/No%20Kings%20Royal%20Slaps%20Cover.jpeg?s"
                "i=that-record-song-access&sv=2024-11-04&sr=b&sig=FkRR%2F0v89I5J5eb5hgbDo%2BrbyQ7SanK2wf9Ds8uTf64%3D",
                "https://thatrecord.blob.core.windows.net/static/songs/LOPKERJO%20-%20No%20Kings%20Royal%20Slaps.mp"
                "3?si=that-record-song-access&sv=2024-11-04&sr=b&sig=qjhYaK74MHP1u5YaXN7lz6inYf5vcIpsWltmYXGCXdY%3D",
                "Rock",
            )

            shine = Song(
                "Shine",
                "Tiga Maine",
                "",
                "https://thatrecord.blob.core.windows.net/static/covers/Shine%20Cover.jpeg?si=that-record-song-ac"
                "cess&sv=2024-11-04&sr=b&sig=whKt3ePeFR5DWD18OAsi9FU25L2JX6bqrhAvW%2FLJ2Rc%3D",
                "https://thatrecord.blob.core.windows.net/static/songs/Tiga%20Maine%20-%20Shine%20(ft.%20Mseventy%"
                "20DeeTee).mp3?si=that-record-song-access&sv=2024-11-04&sr=b&sig=hVbaVwnEedtjBnqBhRbYdyELg2mzDH63gKDbQb"
                "tUCfY%3D",
                "Hip Hop",
            )

            db.session.add_all(
                [
                    WHATEVER_I_PLEASE,
                    next_stop_planet_earth,
                    bring_dat,
                    raboday_savon,
                    no_kings_royal_slaps,
                    shine,
                ]
            )

            db.session.commit()
            # logging that seed is successful
            critical_logger.critical("Database Seeded, all user accounts removed")
            click.echo(">>> Songs successfully added to DB")

        except Exception as e:
            # logging that seed failed
            click.echo(
                f">>> Unable to add songs to DB: {e}\n\nSongs may have been added already, or an error occurred"
            )
            error_logger.error("Failed to seed database")


@app.cli.command(name="prod")
def prod_server():
    """Runs flask using a server suitable for production (gunicorn), able to handle requests more effectively"""

    # command to run gunicorn server
    cmd = [
        "waitress-serve",
        "--host=0.0.0.0",  # IP address of host
        "--port=5000",  # port number
        "app.app",  # where app is defined
    ]

    print(">>> Running Flask on Production Server")
    print(">>>Flask running on http://127.0.0.1:5000")
    subprocess.run(cmd, check=True)
