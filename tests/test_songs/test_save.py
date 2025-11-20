import pytest
from flask_login import login_user

from config import Song, db, User, Playlist
from tests.test_config import test_app, app, client


@pytest.fixture
def test_songs():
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

    return test_song

@pytest.fixture
def test_user():
    user = User("email", "username", "password")

    with test_app.app_context():
        with test_app.test_request_context():
            db.session.add(user)
            db.session.commit()

    return user

@pytest.fixture
def test_playlist(test_user):
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)

            test_playlist = Playlist("test_playlist", "email@email.com")
            test_user.playlists.append(test_playlist)

    return test_playlist

def test_unauthenticated_access(app, client):
    with test_app.app_context():
        with test_app.test_request_context():
            response = client.get("/songs", follow_redirects=True)

            assert response.status_code == 200
            assert b"Login" in response.data
            assert b"Please log in to access this page" in response.data

def test_save_bad_playlist(app, client, test_user, test_songs, test_playlist):
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_song = db.session.merge(test_songs)

            test_playlist = db.session.merge(test_playlist)

            response = client.post(f"/save/{test_song.id}/not an id")

            assert response.status_code == 200
            assert b"Playlist or song does not exist" in response.data
            assert len(test_playlist.stored_songs) == 0

def test_save_bad_song(app, client, test_user, test_songs, test_playlist):
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_playlist = db.session.merge(test_playlist)

            response = client.post(f"/save/not an id/{test_playlist.id}")

            assert response.status_code == 200
            assert b"Playlist or song does not exist" in response.data
            assert len(test_playlist.stored_songs) == 0

def test_save_bad_both(app, client, test_user, test_songs, test_playlist):
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_song = db.session.merge(test_songs)

            test_playlist = db.session.merge(test_playlist)

            response = client.post(f"/save/not an id/also not an id")

            assert response.status_code == 200
            assert b"Playlist or song does not exist" in response.data
            assert len(test_playlist.stored_songs) == 0

def test_save_already_in_playlist(app, client, test_user, test_songs, test_playlist):
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_song = db.session.merge(test_songs)

            test_playlist = db.session.merge(test_playlist)
            test_playlist.stored_songs.append(test_song)

            response = client.post(f"/save/{test_song.id}/{test_playlist.id}")

            assert response.status_code == 200
            assert b"Song is already in playlist" in response.data
            assert len(test_playlist.stored_songs) == 1

def test_save_successful(app, client, test_user, test_songs, test_playlist):
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_song = db.session.merge(test_songs)

            test_playlist = db.session.merge(test_playlist)

            response = client.post(f"/save/{test_song.id}/{test_playlist.id}")

            assert response.status_code == 200
            assert b"Song saved in test_playlist" in response.data
            assert len(test_playlist.stored_songs) == 1
            assert test_playlist.stored_songs[0].title == "test_song"
