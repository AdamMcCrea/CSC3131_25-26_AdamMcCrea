from flask import Blueprint, render_template, flash, url_for
from flask_login import login_required, current_user
from unicodedata import category
from werkzeug.utils import redirect

from accounts.views import login
from config import Playlist, db, Song
from playlists.forms import AddForm

playlists_bp = Blueprint("playlists", __name__, template_folder="templates")

@playlists_bp.route("/playlists",  methods=["GET", "POST"])
@login_required
def playlists():
    playlists = Playlist.query.filter(Playlist.user_email == current_user.email).all()
    form = AddForm()

    if form.validate_on_submit():
        new_playlist = Playlist(f"{form.name.data}", current_user.email)
        duplicate = False
        for playlist in playlists:
            if form.name.data == playlist.name:
                duplicate = True

        if duplicate:
            flash("This Playlist Already exists", category="danger")
        else:
            current_user.playlists.append(new_playlist)
            db.session.commit()

            playlists = Playlist.query.filter(Playlist.user_email == current_user.email).all()

        return render_template("playlists/playlists.html", playlists=playlists, form=form)

    return render_template("playlists/playlists.html", playlists=playlists, form=form)

@playlists_bp.route("/playlist_details/<playlist_id>",  methods=["GET", "POST"])
@login_required
def playlist_details(playlist_id):
    playlist = Playlist.query.filter(Playlist.id == playlist_id).first()

    return render_template("playlists/playlist_details.html", name=playlist.name, id=playlist.id,
                           songs=playlist.stored_songs)

@playlists_bp.route("/delete_playlist/<playlist_id>", methods=["GET", "POST"])
@login_required
def delete_playlist(playlist_id):
    playlist = Playlist.query.filter(Playlist.id == playlist_id).first()
    db.session.delete(playlist)
    db.session.commit()

    return redirect(url_for("playlists.playlists"))

@playlists_bp.route("/remove_song/<song_id>/<playlist_id>")
@login_required
def remove_song(song_id, playlist_id):
    song = Song.query.filter(Song.id == song_id).first()
    playlist = Playlist.query.filter(Playlist.id == playlist_id).first()

    playlist.stored_songs.remove(song)
    db.session.commit()

    return redirect(url_for("playlists.playlist_details", playlist_id=f"{playlist.id}"))

@playlists_bp.route("/play_playlist/<playlist_id>", methods=["GET", "POST"])
@login_required
def play_playlist(playlist_id):
    playlist = Playlist.query.filter(Playlist.id == playlist_id).first()







