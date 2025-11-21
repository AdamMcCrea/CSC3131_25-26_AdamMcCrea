from flask import Blueprint, render_template, flash, url_for, session, request, abort
from flask_login import login_required, current_user
from werkzeug.utils import redirect

from playlists.forms import AddForm
from security.logger import error_logger, app_warning_log, app_info_log

playlists_bp = Blueprint("playlists", __name__, template_folder="templates")


@playlists_bp.route("/playlists", methods=["GET", "POST"])
@login_required
def playlists():
    from config import Playlist, db, Song

    try:
        playlists = Playlist.query.filter(
            Playlist.user_email == current_user.email
        ).all()
        form = AddForm()

        if form.validate_on_submit():
            new_playlist = Playlist(f"{form.name.data}", current_user.email)
            duplicate = False
            for playlist in playlists:
                if form.name.data == playlist.name:
                    duplicate = True

            if duplicate:
                flash("This Playlist Already exists", category="danger")
                app_warning_log(
                    "User attempted to create playlist that already exists",
                    playlist=form.name.data,
                )
            else:
                current_user.playlists.append(new_playlist)
                db.session.commit()
                app_info_log("User added playlist", playlist=form.name.data)

                playlists = Playlist.query.filter(
                    Playlist.user_email == current_user.email
                ).all()

            return render_template(
                "playlists/playlists.html", playlists=playlists, form=form
            )

        return render_template(
            "playlists/playlists.html", playlists=playlists, form=form
        )

    except Exception as e:
        error_logger.error(
            f"An error occurred while displaying playlists page - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@playlists_bp.route("/playlist_details/<playlist_id>", methods=["GET", "POST"])
@login_required
def playlist_details(playlist_id):
    from config import Playlist, db, Song

    try:
        playlist = Playlist.query.filter(Playlist.id == playlist_id).first()

        return render_template(
            "playlists/playlist_details.html",
            name=playlist.name,
            id=playlist.id,
            songs=playlist.stored_songs,
        )
    except Exception:
        error_logger.error(
            "An error occurred while getting playlist details",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@playlists_bp.route("/delete_playlist/<playlist_id>", methods=["GET", "POST"])
@login_required
def delete_playlist(playlist_id):
    from config import Playlist, db, Song

    try:
        playlist = Playlist.query.filter(Playlist.id == playlist_id).first()
        app_info_log("Playlist Deleted", playlist=playlist.name)
        db.session.delete(playlist)
        db.session.commit()

        return redirect(url_for("playlists.playlists"))
    except Exception as e:
        error_logger.error(
            f"An error occurred while deleting a playlist - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@playlists_bp.route("/remove_song/<song_id>/<playlist_id>")
@login_required
def remove_song(song_id, playlist_id):
    from config import Playlist, db, Song

    try:
        song = Song.query.filter(Song.id == song_id).first()
        playlist = Playlist.query.filter(Playlist.id == playlist_id).first()

        playlist.stored_songs.remove(song)
        db.session.commit()

        app_info_log(
            "Song removed from playlist", song=song.title, playlist=playlist.name
        )

        return redirect(
            url_for("playlists.playlist_details", playlist_id=f"{playlist.id}")
        )

    except Exception as e:
        error_logger.error(
            f"An error occurred while removing a song from a playlist - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@playlists_bp.route("/start_playlist/<playlist_id>", methods=["GET", "POST"])
@login_required
def start_playlist(playlist_id):
    from config import Playlist, db, Song

    try:
        playlist = Playlist.query.filter(Playlist.id == playlist_id).first()

        if len(playlist.stored_songs) > 0:
            songs_serialized = []
            for song in playlist.stored_songs:
                songs_serialized.append(
                    {
                        "id": song.id,
                        "title": song.title,
                        "artist": song.artist,
                        "path": song.song,
                    }
                )

            session["current_playlist"] = {
                "id": playlist.id,
                "name": playlist.name,
                "songs": songs_serialized,
                "count": 0,
            }

            session["current_song"] = {
                "id": playlist.stored_songs[0].id,
                "title": playlist.stored_songs[0].title,
                "artist": playlist.stored_songs[0].artist,
                "path": playlist.stored_songs[0].song,
            }
        else:
            app_warning_log(
                "User attempted to play empty playlist", playlist=playlist.name
            )
            flash("No Songs In Playlist", category="danger")

        flash("Playlist Loaded", category="info")
        app_info_log("User loaded playlist", playlist=playlist.name)

        return redirect(
            url_for("playlists.playlist_details", playlist_id=f"{playlist.id}")
        )
    except Exception as e:
        error_logger.error(
            f"An error occurred while loading a playlist to the player - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@playlists_bp.route("/next_song", methods=["GET", "POST"])
def next_song():
    from config import Playlist, db, Song

    try:
        if current_user.is_authenticated:
            if "current_playlist" not in session:
                flash("Please load a playlist to skip songs", category="danger")
                app_warning_log(
                    "User skipped song when no playlist loaded",
                    email=current_user.email,
                )
                return redirect(request.referrer)

            playlist = Playlist.query.filter(
                Playlist.id == session["current_playlist"]["id"]
            ).first()
            if playlist is None:
                flash("Please load a playlist to skip songs", category="danger")
                app_warning_log(
                    "User skipped song with None type playlist",
                    email=current_user.email,
                )
                return redirect(request.referrer)

            if int(session["current_playlist"]["count"]) + 1 < len(
                playlist.stored_songs
            ):
                prev_title = session["current_song"]["title"]

                session["current_playlist"]["count"] = (
                    int(session["current_playlist"]["count"]) + 1
                )
                count = int(session["current_playlist"]["count"])

                session["current_song"] = {
                    "id": playlist.stored_songs[count].id,
                    "title": playlist.stored_songs[count].title,
                    "artist": playlist.stored_songs[count].artist,
                    "path": playlist.stored_songs[count].song,
                }
                app_info_log(
                    "User skipped song", song=prev_title, playlist=playlist.name
                )

            return redirect(request.referrer)

    except Exception as e:
        error_logger.error(
            f"An error occurred while skipping a song - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@playlists_bp.route("/last_song", methods=["GET", "POST"])
def last_song():
    from config import Playlist, db, Song

    try:
        if current_user.is_authenticated:
            if "current_playlist" not in session:
                flash("Please load a playlist to back-skip songs", category="danger")
                app_warning_log(
                    "User backward skipped song when no playlist loaded",
                    email=current_user.email,
                )
                return redirect(request.referrer)

            playlist = Playlist.query.filter(
                Playlist.id == session["current_playlist"]["id"]
            ).first()
            if playlist is None:
                flash("Please load a playlist to back-skip songs", category="danger")
                app_warning_log(
                    "User backward skipped song with None type playlist",
                    email=current_user.email,
                )
                return redirect(request.referrer)

            if int(session["current_playlist"]["count"]) - 1 >= 0:
                prev_title = session["current_song"]["title"]

                session["current_playlist"]["count"] = (
                    int(session["current_playlist"]["count"]) - 1
                )
                count = int(session["current_playlist"]["count"])

                session["current_song"] = {
                    "id": playlist.stored_songs[count].id,
                    "title": playlist.stored_songs[count].title,
                    "artist": playlist.stored_songs[count].artist,
                    "path": playlist.stored_songs[count].song,
                }
                app_info_log(
                    "User backward skipped song",
                    song=prev_title,
                    playlist=playlist.name,
                )

            return redirect(request.referrer)
    except Exception as e:
        error_logger.error(
            f"An error occurred while going back to previous song - {e}",
            extra={"ip": request.remote_addr},
        )
