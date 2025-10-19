from flask import Flask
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

db = SQLAlchemy(app)
migrate = Migrate(app, db)




class User(db.Model):
    email = db.Column(db.String(100), primary_key=True, nullable=False)
    username = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(120), unique=True, nullable=False)

    playlists = db.relationship("Playlist", back_populates="user")

    def __init__(self, email, username, password):
        self.email = email
        self.username = username
        self.password = password

class Song(db.Model):
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    title = db.Column(db.String(100), nullable=False)
    artist = db.Column(db.String(100), nullable=False)
    meaning = db.Column(db.String(1000), nullable=True)

    playlists = db.relationship("Playlist", secondary = "playlist_songs", back_populates = "songs")

class Playlist(db.Model):
    id = db.Column(db.Integer, primary_key = True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    user_email = db.Column(db.String(100), db.ForeignKey("user.email"), nullable = False)

    user = db.relationship('User', back_populates='playlists')

    stored_songs = db.relationship("Song", secondary = "playlist_songs", back_populates = "playlists")

playlist_songs = db.Table("playlist_songs",
                          db.Column("playlist_id", db.Integer, db.ForeignKey("playlist.id"), primary_key = True),
                          db.Column("song_id", db.Integer, db.ForeignKey("song.id"), primary_key = True),
                          db.Column("position", db.Integer))




