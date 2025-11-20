import pytest
from flask import session
from flask_login import login_user

from config import Song, db, User
from tests.test_config import test_app, client, app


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

def test_unauthenticated_access(app, client):
    with test_app.app_context():
        with test_app.test_request_context():
            response = client.get("/songs", follow_redirects=True)

            assert response.status_code == 200
            assert b"Login" in response.data
            assert b"Please log in to access this page" in response.data

def test_play(app, client, test_user, test_songs):
    with test_app.app_context():
        with test_app.test_request_context():
            test_user = db.session.merge(test_user)
            login_user(test_user)

            test_song = db.session.merge(test_songs)

            response = client.get(f"/play/{test_song.id}", headers={"Referer": "/"}, follow_redirects=True)
            with client.session_transaction() as session:
                assert response.status_code == 200
                assert b"Welcome" in response.data
                assert session["current_song"]["id"] == test_song.id

