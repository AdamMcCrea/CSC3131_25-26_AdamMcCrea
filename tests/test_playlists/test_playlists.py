import logging
import pytest
from flask_login import login_user

from config import Song, db, User, Playlist, playlist_songs
from tests.test_config import test_app, client, app

@pytest.fixture(autouse=True)
def no_file_logging(monkeypatch):
    """patches loggers so they do not actually write to logger files"""
    for logger_name in ["app_logger", "err_logger", "crit_logger"]:
        logger = logging.getLogger(logger_name)
        logger.handlers = []

@pytest.fixture
def test_songs():
    """adds two test songs to test db"""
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
    """adds test user to test db"""
    user = User("email", "username", "password")

    with test_app.app_context():
        with test_app.test_request_context():
            db.session.add(user)
            db.session.commit()

    return user

@pytest.fixture
def test_playlists(test_user, test_songs):
    """adds two test playlists to test db"""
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

def test_unauthenticated_access(app, client):
    """ensures page cannot be accessed by unauthenticated user"""
    with test_app.app_context():
        with test_app.test_request_context():
            response = client.get("/songs", follow_redirects=True)

            assert response.status_code == 200
            assert b"Login" in response.data
            assert b"Please log in to access this page" in response.data

def test_playlists_display(app, client, test_user, test_playlists):
    """tests that all playlists assigned to user are displayed on playlists page"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)


            response = client.get("/playlists")

            assert response.status_code == 200
            assert b"test_playlist" in response.data
            assert b"test_playlist_2" in response.data

def test_adding_existing_playlist(app, client, test_user, test_playlists):
    """tests that the user cannot add a playlist with the same name as an existing playlist"""
    data = {
        "name": "test_playlist"
    }
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            response = client.post("/playlists", data=data)

            assert response.status_code == 200
            assert b"This Playlist Already exists" in response.data
            assert len(test_user.playlists) == 2

def test_add_playlist(app, client, test_user, test_playlists):
    """tests that the user can add a new playlist to their account if the name is new"""
    data = {
        "name": "new_playlist"
    }
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            response = client.post("/playlists", data=data)

            assert response.status_code == 200
            assert len(test_user.playlists) == 3
            playlist_names = [playlist.name for playlist in test_user.playlists]
            assert "new_playlist" in playlist_names

def test_playlist_details(app, client, test_user, test_songs, test_playlists):
    """tests that playlist details (name and songs in playlist) are correctly displayed in playlist details page"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_playlist = db.session.merge(test_playlists)

            response = client.get(f"/playlist_details/{test_playlist.id}")

            assert response.status_code == 200
            assert b"test_playlist" in response.data
            assert b"test_song" in response.data
            assert b"test_song_2" in response.data

def test_delete_playlist(app, client, test_user, test_songs, test_playlists):
    """tests that a playlist is successfully removed from the user's account in test db"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_playlist = db.session.merge(test_playlists)

            response = client.post(f"/delete_playlist/{test_playlist.id}", follow_redirects=True)

            assert response.status_code == 200
            assert len(test_user.playlists) == 1
            assert test_playlist not in test_user.playlists

def test_remove_song(app, client, test_user, test_songs, test_playlists):
    """tests that a song is successfully removed from specified playlist in test db"""
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_songs = [db.session.merge(song) for song in test_songs]
            test_song = db.session.merge(test_songs[0])

            test_playlist = db.session.merge(test_playlists)

            response = client.get(f"/remove_song/{test_song.id}/{test_playlist.id}", follow_redirects=True)

            assert response.status_code == 200
            assert len(test_playlist.stored_songs) == 1
            assert test_playlist.stored_songs[0].title == "test_song_2"









