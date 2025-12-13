from http.client import responses

import logging
import pytest
from flask_login import login_user
from requests import session

from config import Song, db, User, Playlist
from playlists.views import remove_song
from tests.test_config import test_app, app, client

@pytest.fixture(autouse=True)
def no_file_logging(monkeypatch):
    """patches loggers so they do not actually write to logger files"""
    for logger_name in ["app_logger", "err_logger", "crit_logger"]:
        logger = logging.getLogger(logger_name)
        logger.handlers = []

@pytest.fixture
def test_songs():
    """Adds 2 test songs to test DB"""
    test_song = Song("test_song", "test",
                            "test_description",
                            "https://thatrecord.blob.core.windows.net/static/covers/Whatever%20I%20please%20cover.jpeg?sp=r&st=2025-11-13T11:11:47Z&se=2025-11-13T19:26:47Z&sv=2024-11-04&sr=b&sig=oGi%2FIhAJ8YfllFLlHYfDFAKRwOS3s3b2uaziZFXNnyw%3D",
                            "https://thatrecord.blob.core.windows.net/static/songs/Chris%20Wolverine%20Matthew%20-%20WHATEVER%20I%20PLEASE.mp3?si=that-record-song-access&sv=2024-11-04&sr=b&sig=vFKja%2FQl8HDtdb7ew7oC6%2FTB%2F2AHixF4CEIWlMZ1P%2FM%3D"
                            , "Hip Hop")

    test_song_2 = Song("test_song_2", "test2",
                                  "test_desc_2",
                                  "https://thatrecord.blob.core.windows.net/static/covers/Next%20Stop%20Planet%20Earth%20Cover.jpeg?si=that-record-song-access&sv=2024-11-04&sr=b&sig=l%2FrcqOYn0PaZblcfZo7YYt3YP9Uyxc4TeYBMRN82IoE%3D",
                                  "https://thatrecord.blob.core.windows.net/static/songs/Dirk%20Dehler%20-%20Next%20Stop%20Planet%20Earth.mp3?si=that-record-song-access&sv=2024-11-04&sr=b&sig=Zh8nxZx9h02n7Wbxwzi1UuUSnaAlkAjPIEAPBA%2FiZ%2F4%3D"
                                  , "Electronic")

    with test_app.app_context():
        db.session.add(test_song)
        db.session.add(test_song_2)
        db.session.commit()

    return [test_song, test_song_2]

@pytest.fixture
def test_user():
    """adds test user to test DB"""
    user = User("email", "username", "password")

    with test_app.app_context():
        with test_app.test_request_context():
            db.session.add(user)
            db.session.commit()

    return user

@pytest.fixture
def test_playlists(test_user, test_songs):
    """Adds two test playlists to test db"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            test_songs = [db.session.merge(song) for song in test_songs]

            test_playlist = Playlist("test_playlist", "email@email.com")
            test_playlist_2 = Playlist("test_playlist_2", "email@email.com")

            test_playlist.stored_songs.extend(test_songs)

            test_user.playlists.extend([test_playlist, test_playlist_2])
            db.session.commit()

    return test_playlist

def test_empty_playlist_loading(app, client, test_user, test_songs, test_playlists):
    """tests that the user cannot load an empty playlist"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_playlist = db.session.merge(test_playlists)
            test_playlist.stored_songs.clear()

            response = client.get(f"/start_playlist/{test_playlist.id}", follow_redirects=True)

            with client.session_transaction() as session:
                assert response.status_code == 200
                assert b"No Songs In Playlist" in response.data
                assert "current_playlist" not in session

def test_playlist_loading(app, client, test_user, test_songs, test_playlists):
    """Tests that a user can successfully load a playlist into a session"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_playlist = db.session.merge(test_playlists)

            response = client.get(f"/start_playlist/{test_playlist.id}", follow_redirects=True)

            with client.session_transaction() as session:
                assert response.status_code == 200
                assert b"Playlist Loaded" in response.data
                assert session["current_playlist"]["name"] == "test_playlist"
                assert len(session["current_playlist"]["songs"]) == 2
                song_titles = [song["title"] for song in session["current_playlist"]["songs"]]
                assert "test_song" in song_titles
                assert "test_song_2" in song_titles
                # .extend() does not guarentee order, so either song could be first
                assert session["current_song"]["title"] == "test_song" or session["current_song"]["title"] == "test_song_2"

def test_no_next_song(app, client, test_user, test_songs, test_playlists):
    """tests that, after a playlist is loaded, if a song is skipped with no new song, nothing happens"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_songs = [db.session.merge(song) for song in test_songs]

            test_playlist = db.session.merge(test_playlists)
            test_playlist.stored_songs.remove(test_songs[0])

            # loading playlist initially
            client.get(f"/start_playlist/{test_playlist.id}", follow_redirects=True)
            with client.session_transaction() as session:
                initial_current_song = session["current_song"]

            response = client.get(f"next_song", headers={"Referer": "/"}, follow_redirects=True)
            with client.session_transaction() as session:
                assert response.status_code == 200
                assert session["current_song"] == initial_current_song

def test_next_song_no_playlist(app, client, test_user, test_songs, test_playlists):
    """tests that the user cannot skip a song when a playlist is not loaded"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_songs = [db.session.merge(song) for song in test_songs]

            test_playlist = db.session.merge(test_playlists)

            response = client.get(f"next_song", headers={"Referer": "/"}, follow_redirects=True)

            assert response.status_code == 200
            assert b"Please load a playlist to skip songs" in response.data

def test_next_song_success(app, client, test_user, test_songs, test_playlists):
    """tests that the user can skip to the next song when a playlist is loaded and next song exists"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_songs = [db.session.merge(song) for song in test_songs]

            test_playlist = db.session.merge(test_playlists)

            # loading playlist initially
            client.get(f"/start_playlist/{test_playlist.id}", follow_redirects=True)
            with client.session_transaction() as session:
                initial_current_song = session["current_song"]

            response = client.get(f"next_song", headers={"Referer": "/"}, follow_redirects=True)

            with client.session_transaction() as session:
                assert response.status_code == 200
                assert session["current_playlist"]["count"] == 1
                assert session["current_song"] != initial_current_song

def test_no_last_song(app, client, test_user, test_songs, test_playlists):
    """tests that the user cannot backward skip if there is no previous song in a loaded playlist"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_playlist = db.session.merge(test_playlists)

            # loading playlist initially
            client.get(f"/start_playlist/{test_playlist.id}", follow_redirects=True)
            with client.session_transaction() as session:
                initial_current_song = session["current_song"]

            response = client.get("/last_song", headers={"Referer": "/"}, follow_redirects=True)
            with client.session_transaction() as session:
                assert response.status_code == 200
                assert session["current_song"] == initial_current_song

def test_last_song_no_playlist(app, client, test_user, test_songs, test_playlists):
    """tests that the user cannot backward skip a song if no playlist is loaded"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_songs = [db.session.merge(song) for song in test_songs]

            test_playlist = db.session.merge(test_playlists)

            response = client.get(f"last_song", headers={"Referer": "/"}, follow_redirects=True)

            assert response.status_code == 200
            assert b"Please load a playlist to back-skip songs" in response.data


def test_last_song_success(app, client, test_user, test_songs, test_playlists):
    """tests that the user can backward skip a if a previous song exists and playlist is loaded"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_playlist = db.session.merge(test_playlists)

            # loading playlist and skipping initial song
            client.get(f"/start_playlist/{test_playlist.id}", follow_redirects=True)
            with client.session_transaction() as session:
                first_song = session["current_song"]
            client.get("/next_song", follow_redirects=True)


            response = client.get(f"last_song", headers={"Referer": "/"}, follow_redirects=True)

            with client.session_transaction() as session:
                assert response.status_code == 200
                assert session["current_playlist"]["count"] == 0
                assert session["current_song"] == first_song

