import logging

import pytest
from flask import request
from flask_login import login_user

from config import User, db
from security.logger import app_info_log, app_warning_log, error_logger, critical_logger
from tests.test_config import test_app, app, client


@pytest.fixture(autouse=True)
def no_file_logging(monkeypatch):
    """patches loggers so they do not actually write to logger files"""
    for logger_name in ["app_logger", "err_logger", "crit_logger"]:
        logger = logging.getLogger(logger_name)
        logger.handlers = []

@pytest.fixture
def test_user():
    user = User("email", "username", "password")

    with test_app.app_context():
        with test_app.test_request_context():
            db.session.add(user)
            db.session.commit()

    return user

def test_app_info_log_email(app, client, caplog):
    """tests that an info log is successfully created in the correct format with an email"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):

            caplog.set_level(logging.INFO, logger="app_logger")

            app_info_log("Test Log", email="test_email")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "INFO"
            assert record.user == "test_email"
            assert record.playlist == "None Selected"
            assert record.song == "None Selected"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message

def test_app_info_log_song(app, client, caplog):
    """tests that an info log is successfully created in the correct format with a song"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):

            caplog.set_level(logging.INFO, logger="app_logger")

            app_info_log("Test Log", song="test_song")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "INFO"
            assert record.user == "Couldn't get email"
            assert record.playlist == "None Selected"
            assert record.song == "test_song"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message

def test_app_info_log_playlist(app, client, caplog):
    """tests that an info log is successfully created in the correct format with an playlist"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):

            caplog.set_level(logging.INFO, logger="app_logger")

            app_info_log("Test Log", playlist="test_playlist")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "INFO"
            assert record.user == "Couldn't get email"
            assert record.playlist == "test_playlist"
            assert record.song == "None Selected"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message

def test_app_info_log_email_and_song(app, client, caplog):
    """tests that an info log is successfully created in the correct format with an email and song"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):

            caplog.set_level(logging.INFO, logger="app_logger")

            app_info_log("Test Log", email="test_email", song="test_song")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "INFO"
            assert record.user == "test_email"
            assert record.playlist == "None Selected"
            assert record.song == "test_song"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message

def test_app_info_log_email_and_playlist(app, client, caplog):
    """tests that an info log is successfully created in the correct format with an email and playlist"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):

            caplog.set_level(logging.INFO, logger="app_logger")

            app_info_log("Test Log", email="test_email", playlist="test_playlist")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "INFO"
            assert record.user == "test_email"
            assert record.playlist == "test_playlist"
            assert record.song == "None Selected"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message

def test_app_info_log_song_and_playlist(app, client, caplog):
    """tests that an info log is successfully created in the correct format with a song and playlist"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):

            caplog.set_level(logging.INFO, logger="app_logger")

            app_info_log("Test Log", song="test_song", playlist="test_playlist")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "INFO"
            assert record.user == "Couldn't get email"
            assert record.playlist == "test_playlist"
            assert record.song == "test_song"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message

def test_app_info_log_all(app, client, caplog):
    """tests that an info log is successfully created in the correct format with an email, song and playlist"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):

            caplog.set_level(logging.INFO, logger="app_logger")

            app_info_log("Test Log", song="test_song", playlist="test_playlist", email="test_email")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "INFO"
            assert record.user == "test_email"
            assert record.playlist == "test_playlist"
            assert record.song == "test_song"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message


def test_app_warning_log_email(app, client, caplog):
    """tests that warning log is successfully created in the correct format with an email"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):
            caplog.set_level(logging.WARNING, logger="app_logger")

            app_warning_log("Test Log", email="test_email")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "WARNING"
            assert record.user == "test_email"
            assert record.playlist == "None Selected"
            assert record.song == "None Selected"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message


def test_app_warning_log_song(app, client, caplog):
    """tests that warning log is successfully created in the correct format with a song"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):
            caplog.set_level(logging.WARNING, logger="app_logger")

            app_warning_log("Test Log", song="test_song")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "WARNING"
            assert record.user == "Couldn't get email"
            assert record.playlist == "None Selected"
            assert record.song == "test_song"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message


def test_app_warning_log_playlist(app, client, caplog):
    """tests that warning log is successfully created in the correct format with a playlist"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):
            caplog.set_level(logging.WARNING, logger="app_logger")

            app_warning_log("Test Log", playlist="test_playlist")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "WARNING"
            assert record.user == "Couldn't get email"
            assert record.playlist == "test_playlist"
            assert record.song == "None Selected"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message


def test_app_warning_log_email_and_song(app, client, caplog):
    """tests that warning log is successfully created in the correct format with an email and song"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):
            caplog.set_level(logging.WARNING, logger="app_logger")

            app_warning_log("Test Log", email="test_email", song="test_song")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "WARNING"
            assert record.user == "test_email"
            assert record.playlist == "None Selected"
            assert record.song == "test_song"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message


def test_app_warning_log_email_and_playlist(app, client, caplog):
    """tests that warning log is successfully created in the correct format with an email and playlist"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):
            caplog.set_level(logging.WARNING, logger="app_logger")

            app_warning_log("Test Log", email="test_email", playlist="test_playlist")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "WARNING"
            assert record.user == "test_email"
            assert record.playlist == "test_playlist"
            assert record.song == "None Selected"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message


def test_app_warning_log_song_and_playlist(app, client, caplog):
    """tests that warning log is successfully created in the correct format with a song and playlist"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):
            caplog.set_level(logging.WARNING, logger="app_logger")

            app_warning_log("Test Log", song="test_song", playlist="test_playlist")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "WARNING"
            assert record.user == "Couldn't get email"
            assert record.playlist == "test_playlist"
            assert record.song == "test_song"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message


def test_app_warning_log_all(app, client, caplog):
    """tests that warning log is successfully created in the correct format with an email, song and playlist"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):
            caplog.set_level(logging.WARNING, logger="app_logger")

            app_warning_log("Test Log", song="test_song", playlist="test_playlist", email="test_email")

            assert len(caplog.records) == 1
            record = caplog.records[0]

            assert record.levelname == "WARNING"
            assert record.user == "test_email"
            assert record.playlist == "test_playlist"
            assert record.song == "test_song"
            assert record.ip == "10.0.0.1"
            assert "Test Log" in record.message

def test_error_logger(app, caplog):
    """tests that error log is successfully created in the correct format"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):

            caplog.set_level(logging.ERROR, logger="err_logger")

            error_logger.error("Test Log", extra={"ip": request.remote_addr})

            record = caplog.records[0]

            assert record.levelname == "ERROR"
            assert "Test Log" in record.message
            assert record.ip == "10.0.0.1"

def test_critical_logger(app, caplog):
    """tests that critical log is successfully created in the correct format"""
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):

            caplog.set_level(logging.CRITICAL, logger="crit_logger")

            critical_logger.critical("Test Log", extra={"ip": request.remote_addr})

            record = caplog.records[0]

            assert record.levelname == "CRITICAL"
            assert "Test Log" in record.message
            assert record.ip == "10.0.0.1"

def test_validation_xxs(app, client, caplog, test_user):
    """tests that suspicious inputs are detected, a warning is logged, and a 400 error is thrown, directing user to
     custom error page"""

    data={
        "search": "<script>"
    }
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):
            app_logger = logging.getLogger("app_logger")
            caplog.set_level(logging.WARNING, logger="app_logger")

            test_user = db.session.merge(test_user)
            login_user(test_user)

            response = client.post("/songs", data=data, follow_redirects=True)

            assert len(caplog.records) > 0
            record = caplog.records[0]
            assert response.status_code == 400
            assert record.levelname == "WARNING"
            assert "Malicious input detected in field: search" in record.message
            assert b"Bad Request Error (400)" in response.data
            assert not b"song" in request.data

def test_validation_sql_inj(app, client, caplog, test_user):
    """tests that suspicious inputs are detected, a warning is logged, and a 400 error is thrown, directing user to
     custom error page"""

    data={
        "search": "SELECT * FROM db"
    }
    with test_app.app_context():
        with test_app.test_request_context("/", environ_base={"REMOTE_ADDR": "10.0.0.1"}):
            app_logger = logging.getLogger("app_logger")
            caplog.set_level(logging.WARNING, logger="app_logger")

            test_user = db.session.merge(test_user)
            login_user(test_user)

            response = client.post("/songs", data=data, follow_redirects=True)

            assert len(caplog.records) > 0
            record = caplog.records[0]
            assert response.status_code == 400
            assert record.levelname == "WARNING"
            assert "Malicious input detected in field: search" in record.message
            assert b"Bad Request Error (400)" in response.data
            assert not b"song" in request.data

