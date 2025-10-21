from flask import Blueprint, render_template, flash
from flask_login import login_required, current_user

from accounts.views import login
from config import Playlist, db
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
            flash("This Playlist Already exists")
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

    return render_template("playlists/playlist_details.html", name=playlist.name,
                           songs=playlist.stored_songs)




