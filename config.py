import random

import click
from flask import Flask
from flask_login import LoginManager, UserMixin
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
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

from security.logger import app_info_log, error_logger

app = Flask(__name__, template_folder="./templates")

# setting up tracing
tracer = TracerProvider()
trace.set_tracer_provider(tracer)
otlp_exporter = OTLPSpanExporter(endpoint="tempo:4317", insecure=True)
span_processor = BatchSpanProcessor(otlp_exporter)
tracer.add_span_processor(span_processor)

# setting up prometheus metrics
metric_reader = PrometheusMetricReader()
meter_provider = MeterProvider(metric_readers=[metric_reader])
metrics.set_meter_provider(meter_provider)

metrics_app = make_wsgi_app()

# defining custom metrics (n.o. requests made, latency per request)
meter = metrics.get_meter("app_meter")
request_counter = meter.create_counter(
    "http_requests_total",
    description="Number of HTTP requests"
)
request_latency = meter.create_histogram(
    "http_request_duration_seconds",
    description="Duration of HTTP requests"
)

# Middleware to record custom metrics (http requests per
class MetricsMiddleware:
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        import time
        start = time.time()
        def custom_start_response(status, headers, exc_info=None):
            duration = time.time() - start
            request_latency.record(duration, {"path": environ.get("PATH_INFO")})
            request_counter.add(1, {"path": environ.get("PATH_INFO")})
            return start_response(status, headers, exc_info)
        return self.app(environ, custom_start_response)

app.wsgi_app = MetricsMiddleware(app.wsgi_app)

# this prevents metrics app overtaking normal flask app, metrics now shown at /metrics
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {
    "/metrics": metrics_app
})

# setting up instrumentors
flask_instrumentor = FlaskInstrumentor()
flask_instrumentor.instrument_app(app)
external_instrumentor = RequestsInstrumentor()
external_instrumentor.instrument()

app.config["SECRET_KEY"] = "EXAMPLE, CHANGE LATER"
app.config["SERVER_NAME"] = "127.0.0.1"

# DB config
app.config["SQLALCHEMY_DATABASE_URI"] = ("mysql+pymysql://avnadmin:AVNS_-epCjblUpmgvSMG_nqt@that-record-"
                                         "adampatchettmccrea-615a.e.aivencloud.com:16458/defaultdb")
app.config["DB_USER"] = "avnadmin"
app.config["DB_PASS"] = "AVNS_-epCjblUpmgvSMG_nqt"
app.config["DB_HOST"] = "that-record-adampatchettmccrea-615a.e.aivencloud.com"
app.config["DB_PORT"] = "16458"
app.config["DB_NAME"] = "defaultdb"

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "accounts.login"


@login_manager.user_loader
def load_user(user_email: str):

    return User.query.get(str(user_email))

# setting up instrumentor on db:
db_engine = create_engine(app.config["SQLALCHEMY_DATABASE_URI"])
db_instrumentor = SQLAlchemyInstrumentor()
db_instrumentor.instrument(engine=db_engine)

db = SQLAlchemy(app, engine_options={"pool_pre_ping": True}) # engine options parameter prevents server has gone away errors
migrate = Migrate(app, db)


class User(db.Model, UserMixin):
    email = db.Column(db.String(100), primary_key=True, nullable=False)
    username = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(120), nullable=False)

    playlists = db.relationship("Playlist", back_populates="user")

    def __init__(self, email, username, password):
        self.email = email
        self.username = username
        self.password = password

    # overriding usermixin
    def get_id(self):
        return self.email

    def verify_pass(self, given_password):
        return self.password == given_password

class Song(db.Model):
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    title = db.Column(db.String(100), nullable=False, unique=True)
    artist = db.Column(db.String(100), nullable=False)
    meaning = db.Column(db.String(1000), nullable=True)
    image = db.Column(db.String(100), nullable=True) # path to image
    song = db.Column(db.String(100), nullable=False, unique=True) # path to song
    genre = db.Column(db.String(100), nullable=True)

    playlists = db.relationship("Playlist", secondary = "playlist_songs", back_populates = "stored_songs")

    def get_all_ids(self):
        ids = [row.id for row in Song.query.all()]
        return ids

    def __init__(self, title, artist, meaning, image, song, genre):
        existing_ids = Song.get_all_ids(self)
        id = random.randint( 100000, 999999)
        while id in existing_ids:
            id = random.randint( 100000, 999999)

        self.id = id
        self.title = title
        self.artist = artist
        self.meaning = meaning
        self.image = image
        self.song = song
        self.genre = genre


class Playlist(db.Model):
    id = db.Column(db.Integer, primary_key = True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    user_email = db.Column(db.String(100), db.ForeignKey("user.email"), nullable = False)

    user = db.relationship('User', back_populates='playlists')

    stored_songs = db.relationship("Song", secondary = "playlist_songs", back_populates = "playlists")

    def get_all_ids(self):
        ids = [row.id for row in Playlist.query.all()]
        return ids

    def __init__(self, name, user_email):
        existing_ids = Playlist.get_all_ids(self)
        id = random.randint( 100000, 999999)
        while id in existing_ids:
            id = random.randint(100000, 999999)

        self.id = id
        self.name = name
        self.user_email = user_email

# linking table between Playlist and Song
playlist_songs = db.Table("playlist_songs",
                          db.Column("playlist_id", db.Integer, db.ForeignKey("playlist.id"), primary_key = True),
                          db.Column("song_id", db.Integer, db.ForeignKey("song.id"), primary_key = True),
                          db.Column("position", db.Integer))


# blueprint handling
from accounts.views import accounts_bp
from songs.views import songs_bp
from playlists.views import playlists_bp

app.register_blueprint(accounts_bp)
app.register_blueprint(songs_bp)
app.register_blueprint(playlists_bp)

@app.cli.command(name="seed")
def seed():

    click.echo(">>> Seed Started")
    db.drop_all()
    db.create_all()

    click.echo(">>> DB rebuilt")

    #add songs to db
    try:
        WHATEVER_I_PLEASE = Song("WHATEVER I PLEASE", "Chris Wolverine Matthew",
                                 "A Braggadocios rap about taking everything life has to offer in order to "
                                 "live well, often by force", "media/song_covers/Whatever I please cover.jpeg",
                                 "media/songs/Chris Wolverine Matthew - WHATEVER I PLEASE.mp3", "Hip Hop")

        next_stop_planet_earth = Song("Next Stop Planet Earth", "Dirk Dehler",
                                      "A sci-fi instrumental that inhibits feelings of space travel",
                                      "media/song_covers/Next Stop Planet Earth Cover.jpeg",
                                      "media/songs/Dirk Dehler - Next Stop Planet Earth.mp3", "Electronic")

        bring_dat = Song("Bring Dat", "Ketsa", "", "", "media/songs/Ketsa - Bring Dat.mp3",
                         "Hip Hop")

        raboday_savon = Song("Raboday Savon lave", "Kreyol Mizik", "",
                             "media/song_covers/Raboday Savon lane cover.jpg",
                             "media/songs/Kreyol Mizik - Raboday Savon lave.mp3", "Electronic")

        no_kings_royal_slaps = Song("No Kings Royal Slaps", "LOPKERJO",
                                    "A satirical rock song mocking Trump's alleged 'authoritarian' policies, "
                                    "with references to the no kings protests",
                                    "media/song_covers/No Kings Royal Slaps Cover.jpeg",
                                    "media/songs/LOPKERJO - No Kings Royal Slaps.mp3", "Rock")

        shine = Song("Shine", "Tiga Maine", "", "media/song_covers/Shine Cover.jpeg",
                     "media/songs/Tiga Maine - Shine (ft. Mseventy DeeTee).mp3", "Hip Hop")

        db.session.add_all([WHATEVER_I_PLEASE, next_stop_planet_earth, bring_dat, raboday_savon,
                            no_kings_royal_slaps, shine])

        db.session.commit()
        app_info_log("Database Seeded")
        click.echo(">>> Songs successfully added to DB")

    except Exception as e:
        click.echo(f">>> Unable to add songs to DB: {e}\n\nSongs may have been added already, or an error occurred")
        error_logger.error("Failed to seed database")






