import logging
import os
from logging.handlers import RotatingFileHandler

from flask import session, request
from flask_login import current_user
from pythonjsonlogger import jsonlogger

# define JSON formatter
JsonFormatter = jsonlogger.JsonFormatter

# using absolute file paths so individual tests can view log files
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(PROJECT_ROOT, "logs")

# creating formats so logs can be processed by JSON
app_log_fields = (
    "%(asctime)s %(levelname)s %(module)s %(funcName)s %(process)s %(message)s %(user)s %(song)s "
    "%(playlist)s %(ip)s"
)
app_formatter = JsonFormatter(app_log_fields, datefmt="%Y-%m-%dT%H:%M:%S")

err_log_fields = (
    "%(asctime)s %(module)s %(funcName)s %(lineno)s %(process)s %(message)s %(ip)s"
)
err_formatter = JsonFormatter(err_log_fields, datefmt="%Y-%m-%dT%H:%M:%S")

crit_log_fields = (
    "%(asctime)s %(module)s %(funcName)s %(lineno)s %(process)s %(message)s"
)

crit_formatter = JsonFormatter(crit_log_fields, datefmt="%Y-%m-%dT%H:%M:%S")

# setting up 3 loggers, to handle: general app diagnostics up to warning, errors in server side code,
# and critical events that require immediate action, each with a rotating file handler to avoid logs becoming too large
app_logger = logging.getLogger("app_logger")
app_logger_file = os.path.join(LOG_DIR, "app.log")
app_logger.setLevel(logging.INFO)
app_file_handler = RotatingFileHandler(
    app_logger_file, maxBytes=5000000, backupCount=3, encoding="utf-8"
)
app_file_handler.setFormatter(app_formatter)
app_file_handler.setLevel(logging.INFO)
app_logger.addHandler(app_file_handler)

error_logger = logging.getLogger("err_logger")
err_logger_file = os.path.join(LOG_DIR, "err.log")
error_logger.setLevel(logging.ERROR)
err_file_handler = RotatingFileHandler(
    err_logger_file, maxBytes=5000000, backupCount=3, encoding="utf-8"
)
err_file_handler.setFormatter(err_formatter)
err_file_handler.setLevel(logging.ERROR)
error_logger.addHandler(err_file_handler)

critical_logger = logging.getLogger("crit_logger")
crit_logger_file = os.path.join(LOG_DIR, "crit.log")
critical_logger.setLevel(logging.CRITICAL)
crit_file_handler = RotatingFileHandler(
    crit_logger_file, maxBytes=5000000, backupCount=3, encoding="utf-8"
)
crit_file_handler.setFormatter(crit_formatter)
crit_file_handler.setLevel(logging.CRITICAL)
critical_logger.addHandler(crit_file_handler)


def app_info_log(message, email="Couldn't get email", song=None, playlist=None):
    """Wrapper for info logger, used to log important, non-problematic info in correct format to represent variables
    defined as parameters, with default values if not available"""
    if current_user.is_authenticated:
        if playlist and song:
            app_logger.info(
                message,
                extra={
                    "user": current_user.email,
                    "song": song,
                    "playlist": playlist,
                    "ip": request.remote_addr,
                },
            )
        elif playlist and not song:
            app_logger.info(
                message,
                extra={
                    "user": current_user.email,
                    "song": session.get("current_song", {}).get(
                        "title", "None Selected"
                    ),
                    "playlist": playlist,
                    "ip": request.remote_addr,
                },
            )
        elif song and not playlist:
            app_logger.info(
                message,
                extra={
                    "user": current_user.email,
                    "song": song,
                    "playlist": session.get("current_playlist", {}).get(
                        "name", "None Selected"
                    ),
                    "ip": request.remote_addr,
                },
            )
        else:
            app_logger.info(
                message,
                extra={
                    "user": current_user.email,
                    "song": session.get("current_song", {}).get(
                        "title", "None Selected"
                    ),
                    "playlist": session.get("current_playlist", {}).get(
                        "name", "None Selected"
                    ),
                    "ip": request.remote_addr,
                },
            )
    else:
        if playlist and song:
            app_logger.info(
                message,
                extra={
                    "user": email,
                    "song": song,
                    "playlist": playlist,
                    "ip": request.remote_addr,
                },
            )
        elif playlist and not song:
            app_logger.info(
                message,
                extra={
                    "user": email,
                    "song": session.get("current_song", {}).get(
                        "title", "None Selected"
                    ),
                    "playlist": playlist,
                    "ip": request.remote_addr,
                },
            )
        elif song and not playlist:
            app_logger.info(
                message,
                extra={
                    "user": email,
                    "song": song,
                    "playlist": session.get("current_playlist", {}).get(
                        "name", "None Selected"
                    ),
                    "ip": request.remote_addr,
                },
            )
        else:
            app_logger.info(
                message,
                extra={
                    "user": email,
                    "song": session.get("current_song", {}).get(
                        "title", "None Selected"
                    ),
                    "playlist": session.get("current_playlist", {}).get(
                        "name", "None Selected"
                    ),
                    "ip": request.remote_addr,
                },
            )


def app_warning_log(message, email="Couldn't get email", song=None, playlist=None):
    """Wrapper for warning logger, used to log warnings that could lead to a security threat or problem in correct
    format, storing variables defined as parameters, with default values if not accessible
    """
    if current_user.is_authenticated:
        if playlist and song:
            app_logger.warning(
                message,
                extra={
                    "user": current_user.email,
                    "song": song,
                    "playlist": playlist,
                    "ip": request.remote_addr,
                },
            )
        elif playlist and not song:
            app_logger.warning(
                message,
                extra={
                    "user": current_user.email,
                    "song": session.get("current_song", {}).get(
                        "title", "None Selected"
                    ),
                    "playlist": playlist,
                    "ip": request.remote_addr,
                },
            )
        elif song and not playlist:
            app_logger.warning(
                message,
                extra={
                    "user": current_user.email,
                    "song": song,
                    "playlist": session.get("current_playlist", {}).get(
                        "name", "None Selected"
                    ),
                    "ip": request.remote_addr,
                },
            )
        else:
            app_logger.warning(
                message,
                extra={
                    "user": current_user.email,
                    "song": session.get("current_song", {}).get(
                        "title", "None Selected"
                    ),
                    "playlist": session.get("current_playlist", {}).get(
                        "name", "None Selected"
                    ),
                    "ip": request.remote_addr,
                },
            )
    else:
        if playlist and song:
            app_logger.warning(
                message,
                extra={
                    "user": email,
                    "song": song,
                    "playlist": playlist,
                    "ip": request.remote_addr,
                },
            )
        elif playlist and not song:
            app_logger.warning(
                message,
                extra={
                    "user": email,
                    "song": session.get("current_song", {}).get(
                        "title", "None Selected"
                    ),
                    "playlist": playlist,
                    "ip": request.remote_addr,
                },
            )
        elif song and not playlist:
            app_logger.warning(
                message,
                extra={
                    "user": email,
                    "song": song,
                    "playlist": session.get("current_playlist", {}).get(
                        "name", "None Selected"
                    ),
                    "ip": request.remote_addr,
                },
            )
        else:
            app_logger.warning(
                message,
                extra={
                    "user": email,
                    "song": session.get("current_song", {}).get(
                        "title", "None Selected"
                    ),
                    "playlist": session.get("current_playlist", {}).get(
                        "name", "None Selected"
                    ),
                    "ip": request.remote_addr,
                },
            )
