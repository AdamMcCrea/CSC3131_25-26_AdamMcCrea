from flask import Blueprint, render_template, flash, request, session, url_for
from flask_login import login_required
from socks import method
from sqlalchemy import or_
from werkzeug.utils import redirect

from config import Song, Playlist, db
from songs.forms import SongSearch

songs_bp = Blueprint("songs", __name__, template_folder="templates")

@login_required
@songs_bp.route("/songs",  methods=["GET", "POST"])
def songs():

    form = SongSearch()
    songs = Song.query.all()
    search=False

    if form.validate_on_submit():
        songs = Song.query.filter(or_(Song.title.ilike(f"{form.search.data}"),
                                      Song.artist.ilike(f"{form.search.data}"))).all()
        search=True

        return render_template("songs/songs.html", songs=songs, form=form, search=search)

    return render_template("songs/songs.html", songs=songs, form=form, search=search)


@login_required
@songs_bp.route("/save/<song_id><playlist_id>", methods=["GET", "POST"])
def save(song_id, playlist_id):
    playlist = Playlist.query.filter_by(Playlist.id == playlist_id).first()
    song = Song.query.filter_by(Song.id == song_id).first()

    if not playlist or song:
        flash("Playlist or song does not exist", category="danger")
        return render_template("songs/songs.html")

    if song in playlist.stored_songs:
        flash("Song is already in playlist", category="danger")
        return render_template("songs/songs.html")

    playlist.stored_songs.append(song)
    db.session.commit()


@login_required
@songs_bp.route("/play/<song_id>", methods=["GET"])
def play(song_id):
    song = Song.query.filter(Song.id == song_id).first()

    if not song:
        flash("Song Not Found", category="danger")
        return redirect(request.referrer)

    session["current_song"] = {
        "id": song.id,
        "title": song.title,
        "artist": song.artist,
        "path": url_for("static", filename = song.song)
    }
    print(session["current_song"].values())
    return redirect(request.referrer)

#
# @login_required
# @songs_bp.route("/skip", methods=["GET", "POST"])
# def skip():
#
#
# @login_required
# @songs_bp.route("/skip", methods=["GET", "POST"])
# def back_skip():





