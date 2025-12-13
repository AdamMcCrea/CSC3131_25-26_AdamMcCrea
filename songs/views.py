from flask import Blueprint, render_template, flash, request, session, abort
from flask_login import login_required
from sqlalchemy import or_
from werkzeug.utils import redirect

from security.logger import error_logger, app_warning_log, app_info_log
from songs.forms import SongSearch

songs_bp = Blueprint("songs", __name__, template_folder="templates")


@songs_bp.route("/songs", methods=["GET", "POST"])
@login_required
def songs():
    """Page to display all songs in DB, with option to store song in DB, and search form to find individual songs"""
    from config import Song  # lazy import to avoid circular import error

    try:
        form = SongSearch()
        songs = Song.query.all()  # querying all songs in DB
        search = False
        # querying DB to find songs that match search given in search form, updating song variable
        if form.validate_on_submit():
            songs = Song.query.filter(
                or_(
                    Song.title.ilike(f"{form.search.data}"),
                    Song.artist.ilike(f"{form.search.data}"),
                    Song.genre.ilike(f"{form.search.data}"),
                )
            ).all()
            search = True

            return render_template(
                "songs/songs.html", songs=songs, form=form, search=search
            )

        return render_template(
            "songs/songs.html", songs=songs, form=form, search=search
        )

    except Exception as e:
        # logging errors if they occur in code
        error_logger.error(
            f"An error occurred when displaying songs page - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@songs_bp.route("/save/<song_id>/<playlist_id>", methods=["GET", "POST"])
@login_required
def save(song_id, playlist_id):
    """stores song represented by song_id in playlist defined by playlist_id"""
    from config import Song, Playlist, db  # lazy import to avoid circular import error

    try:
        all_songs = Song.query.all()
        form = SongSearch()
        # querying song and playlist represented by inputted ids
        playlist = Playlist.query.filter(Playlist.id == playlist_id).first()
        song = Song.query.filter(Song.id == song_id).first()

        # alerting and logging if song or playlist doesn't exist
        if not playlist or not song:
            flash("Playlist or song does not exist", category="danger")
            error_logger.error(
                "Playlist or song does not exist when saving song",
                extra={"ip": request.remote_addr},
            )
            return render_template(
                "songs/songs.html", songs=all_songs, form=form, search=False
            )

        # alerting and logging that song already exists in playlist
        if song in playlist.stored_songs:
            flash("Song is already in playlist", category="danger")
            app_warning_log("User adding existing song to playlist")
            return render_template(
                "songs/songs.html", songs=all_songs, form=form, search=False
            )

        # storing song in playlist if above checks passed, alerting and logging this too
        playlist.stored_songs.append(song)
        flash(f"Song saved in {playlist.name}", category="info")
        db.session.commit()
        app_info_log("User saved song", song=song.title, playlist=playlist.name)

        return render_template(
            "songs/songs.html", songs=all_songs, form=form, search=False
        )
    except Exception as e:
        # logging errors if they appear in the code
        error_logger.error(
            f"An error occurred when saving a song - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@songs_bp.route("/play/<song_id>", methods=["GET"])
@login_required
def play(song_id):
    """Plays a song represented by song_id by updating song session variable to point to song being played and reloads
    page, this plays song via JS player"""
    from config import Song  # lazy import to avoid circular import error

    try:
        song = Song.query.filter(
            Song.id == song_id
        ).first()  # querying song represented by song id

        # alerting and logging if non-existent song is played
        if not song:
            flash("Song Not Found", category="danger")
            return redirect(request.referrer)

        session["current_song"] = {
            "id": song.id,
            "title": song.title,
            "artist": song.artist,
            "path": song.song,
        }

        app_info_log("User played song", song=song.title)
        return redirect(request.referrer)  # reloading page to update player
    except Exception as e:
        # logging errors that appear in the code
        error_logger.error(
            f"An error occurred while loading a song to player - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)
