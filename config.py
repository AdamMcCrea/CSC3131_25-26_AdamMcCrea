from random import Random

from flask import Flask
from flask_login import LoginManager, UserMixin
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from mypyc.ir.ops import Integer

app = Flask(__name__, template_folder="./templates")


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

@login_manager.user_loader
def load_user(user_id: int):

    return User.query.get(int(user_id))


db = SQLAlchemy(app)
migrate = Migrate(app, db)


class User(db.Model, UserMixin):
    email = db.Column(db.String(100), primary_key=True, nullable=False)
    username = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(120), unique=True, nullable=False)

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
    title = db.Column(db.String(100), nullable=False)
    artist = db.Column(db.String(100), nullable=False)
    meaning = db.Column(db.String(1000), nullable=True)
    image = db.Column(db.String(100), nullable=True) # path to image

    playlists = db.relationship("Playlist", secondary = "playlist_songs", back_populates = "stored_songs")

    def get_all_ids(self):
        ids = [row.id for row in Song.query.all()]
        return ids

    def __init__(self, title, artist, meaning):
        existing_ids = Song.get_all_ids(self)
        id = Random.randint(self, 100000, 999999)
        while id not in existing_ids:
            id = Random.randint(self, 100000, 999999)

        self.id = id
        self.title = title
        self.artist = artist
        self.meaning = meaning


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
        id = Random.randint(self, 100000, 999999)
        while id not in existing_ids:
            id = Random.randint(self, 100000, 999999)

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

app.register_blueprint(accounts_bp)
app.register_blueprint(songs_bp)




