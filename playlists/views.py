from flask import Blueprint, render_template, flash, url_for, session, request, abort
from flask_login import login_required, current_user
from werkzeug.utils import redirect

from playlists.forms import AddForm
from security.logger import error_logger, app_warning_log, app_info_log

playlists_bp = Blueprint("playlists", __name__, template_folder="templates")


@playlists_bp.route("/playlists", methods=["GET", "POST"])
@login_required
def playlists():
    """Page to display the playlists assigned to a user's account, and allow them to add more via the add form"""
    from config import Playlist, db  # lazy import to avoid circular import

    try:
        # getting user's playlists from DB
        playlists = Playlist.query.filter(
            Playlist.user_email == current_user.email
        ).all()
        form = AddForm()

        if form.validate_on_submit():
            # Assigning new user playlist when add form used, as long as a playlist with that name is not already
            # defined
            new_playlist = Playlist(f"{form.name.data}", current_user.email)
            duplicate = False
            for playlist in playlists:
                if form.name.data == playlist.name:
                    duplicate = True

            if duplicate:
                # logging that user attempted to create duplicate playlist
                flash("This Playlist Already exists", category="danger")
                app_warning_log(
                    "User attempted to create playlist that already exists",
                    playlist=form.name.data,
                )
            else:
                # adding new playlist to user account
                current_user.playlists.append(new_playlist)
                db.session.commit()
                app_info_log("User added playlist", playlist=form.name.data)

                # re-querying playlists so new playlist appears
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
        # logging errors that appear in code
        error_logger.error(
            f"An error occurred while displaying playlists page - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@playlists_bp.route("/playlist_details/<playlist_id>", methods=["GET", "POST"])
@login_required
def playlist_details(playlist_id):
    """displays the details of a particular playlist (name and songs in playlist), defined by playlist_id"""
    from config import Playlist  # lazy import to avoid circular import

    try:
        # get playlist defined by playlist_id and passes into template so it can be rendered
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
    """deletes the playlist defined by playlist_id"""
    from config import Playlist, db  # lazy import to avoid circular import

    try:
        # querying defined playlist from DB and removes it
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
    """
    removes a song defined by song_id from a playlist defined by playlist_id, song must appear in DB as it is displayed
    by playlist_details()"""
    from config import Playlist, db, Song  # lazy import to avoid circular import

    try:
        # queries song and playlist defined by id parameters
        song = Song.query.filter(Song.id == song_id).first()
        playlist = Playlist.query.filter(Playlist.id == playlist_id).first()

        # removes song from list of stored songs in DB
        playlist.stored_songs.remove(song)
        db.session.commit()

        # logging song removal
        app_info_log(
            "Song removed from playlist", song=song.title, playlist=playlist.name
        )

        # displays playlist details again with song removed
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
    """loads playlist to session so songs in playlist can be played in order"""
    from config import Playlist  # lazy import to avoid circular import

    try:
        playlist = Playlist.query.filter(Playlist.id == playlist_id).first()

        # if there are songs in the playlist, serialise songs in the playlist and store it in user session, so songs
        # can be accessed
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
                "count": 0,  # position of song being played in playlist
            }

            # updating current song session variable
            session["current_song"] = {
                "id": playlist.stored_songs[0].id,
                "title": playlist.stored_songs[0].title,
                "artist": playlist.stored_songs[0].artist,
                "path": playlist.stored_songs[0].song,
            }
        else:
            # logs and alerts user that empty playlist tried to be loaded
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
        # logging errors that occur in code
        error_logger.error(
            f"An error occurred while loading a playlist to the player - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@playlists_bp.route("/next_song", methods=["GET", "POST"])
def next_song():
    """Uses stored playlist in user session to play the next song in playlist (count+1)"""
    from config import Playlist  # lazy import to avoid circular import

    try:
        # ensures skip not used when playlist isn't loaded, and user is authenticated, logging if playlist not loaded
        if current_user.is_authenticated:
            if "current_playlist" not in session:
                flash("Please load a playlist to skip songs", category="danger")
                app_warning_log(
                    "User skipped song when no playlist loaded",
                    email=current_user.email,
                )
                return redirect(request.referrer)  # reloading page to update player

            playlist = Playlist.query.filter(
                Playlist.id == session["current_playlist"]["id"]
            ).first()
            # ensures skip not used when playlist isn't loaded, logging if attempted
            if playlist is None:
                flash("Please load a playlist to skip songs", category="danger")
                app_warning_log(
                    "User skipped song with None type playlist",
                    email=current_user.email,
                )
                return redirect(request.referrer)  # reloading page to update player

            # skips to next song if another song exists in DB by updating song session variable
            if int(session["current_playlist"]["count"]) + 1 < len(
                playlist.stored_songs
            ):
                prev_title = session["current_song"]["title"]  # used for logging

                session["current_playlist"]["count"] = (
                    int(session["current_playlist"]["count"])
                    + 1  # increasing count by one to current song position
                )
                count = int(session["current_playlist"]["count"])

                # updating song session variable to represent new song
                session["current_song"] = {
                    "id": playlist.stored_songs[count].id,
                    "title": playlist.stored_songs[count].title,
                    "artist": playlist.stored_songs[count].artist,
                    "path": playlist.stored_songs[count].song,
                }
                app_info_log(
                    "User skipped song", song=prev_title, playlist=playlist.name
                )

            return redirect(request.referrer)  # reloading page to update player

    except Exception as e:
        # logging errors that occur in code
        error_logger.error(
            f"An error occurred while skipping a song - {e}",
            extra={"ip": request.remote_addr},
        )
        abort(500)


@playlists_bp.route("/last_song", methods=["GET", "POST"])
def last_song():
    """Uses  playlist session variable to play the previous song"""
    from config import Playlist  # lazy import to avoid circular import

    try:
        # ensures skip not used when playlist isn't loaded, and user is authenticated, logging if playlist not loaded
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
            # ensures playlist exists in DB, logging if not
            if playlist is None:
                flash("Please load a playlist to back-skip songs", category="danger")
                app_warning_log(
                    "User backward skipped song with None type playlist",
                    email=current_user.email,
                )
                return redirect(request.referrer)  # reloading page to update player

            # storing previous song in DB as session variable, if previous song exists in playlist
            if int(session["current_playlist"]["count"]) - 1 >= 0:
                prev_title = session["current_song"]["title"]  # for logging

                session["current_playlist"]["count"] = (
                    int(session["current_playlist"]["count"])
                    - 1  # decrementing count variable to represent new song position
                )
                count = int(session["current_playlist"]["count"])

                # updating song session variable to represent new song
                session["current_song"] = {
                    "id": playlist.stored_songs[count].id,
                    "title": playlist.stored_songs[count].title,
                    "artist": playlist.stored_songs[count].artist,
                    "path": playlist.stored_songs[count].song,
                }
                # logging that back-skip occurred
                app_info_log(
                    "User backward skipped song",
                    song=prev_title,
                    playlist=playlist.name,
                )

            return redirect(request.referrer)  # reloading page to update player
    except Exception as e:
        # logging errors that occur in code
        error_logger.error(
            f"An error occurred while going back to previous song - {e}",
            extra={"ip": request.remote_addr},
        )
