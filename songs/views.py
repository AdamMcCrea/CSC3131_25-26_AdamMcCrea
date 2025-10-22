from flask import Blueprint, render_template, flash, request, session, url_for
from flask_login import login_required
from sqlalchemy import or_
from werkzeug.utils import redirect

from config import Song, Playlist, db
from songs.forms import SongSearch

songs_bp = Blueprint("songs", __name__, template_folder="templates")


@songs_bp.route("/songs",  methods=["GET", "POST"])
@login_required
def songs():

    form = SongSearch()
    songs = Song.query.all()
    search=False

    if form.validate_on_submit():
        songs = Song.query.filter(or_(Song.title.ilike(f"{form.search.data}"),
                                      Song.artist.ilike(f"{form.search.data}"),
                                      Song.genre.ilike(f"{form.search.data}"))).all()
        search=True

        return render_template("songs/songs.html", songs=songs, form=form, search=search)

    return render_template("songs/songs.html", songs=songs, form=form, search=search)


@songs_bp.route("/save/<song_id>/<playlist_id>", methods=["GET", "POST"])
@login_required
def save(song_id, playlist_id):
    all_songs = Song.query.all()
    form=SongSearch()
    playlist = Playlist.query.filter(Playlist.id == playlist_id).first()
    song = Song.query.filter(Song.id == song_id).first()

    if not playlist or not song:
        flash("Playlist or song does not exist", category="danger")
        return render_template("songs/songs.html", songs = all_songs, form=form, search=False)

    if song in playlist.stored_songs:
        flash("Song is already in playlist", category="danger")
        return render_template("songs/songs.html", songs = all_songs, form=form, search=False)

    playlist.stored_songs.append(song)
    flash(f"Song saved in {playlist.name}", category="info")
    db.session.commit()

    return render_template("songs/songs.html", songs = all_songs, form=form, search=False)



@songs_bp.route("/play/<song_id>", methods=["GET"])
@login_required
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
    return redirect(request.referrer)







