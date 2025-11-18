import random

import pytest
from flask import Flask
from flask_login import UserMixin, LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

test_app = Flask(__name__, template_folder="../templates")

test_app.config["SECRET_KEY"] = "TEST"
test_app.config["SERVER_NAME"] = "127.0.0.1"
test_app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
test_app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

login_manager = LoginManager()
login_manager.init_app(test_app)
login_manager.login_view = "accounts.login"

@login_manager.user_loader
def load_user(user_email: str):

    return User.query.get(str(user_email))

db = SQLAlchemy(test_app)

test_migrate = Migrate(test_app, db)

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
    image = db.Column(db.String(1000), nullable=True) # path to image will be very large because of shared storage urls
    song = db.Column(db.String(1000), nullable=False) # path to song will be very large because of shared storage urls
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



@pytest.fixture
def setup_db():
    test_app.config["TESTING"] = True
    with test_app.app_context():
        db.drop_all()
        db.create_all()

        return db

@pytest.fixture
def client():
    return test_app.test_client()