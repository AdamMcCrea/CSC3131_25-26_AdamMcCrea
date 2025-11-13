import logging
from logging.handlers import RotatingFileHandler

from flask import session, request
from flask_login import current_user
from pythonjsonlogger import jsonlogger

# define JSON formatter
JsonFormatter = jsonlogger.JsonFormatter

# creating formats so logs can be processed by JSON
app_log_fields = "%(asctime)s %(levelname)s %(module)s %(funcName)s %(process)s %(message)s %(user)s %(song)s %(playlist)s %(ip)s"
app_formatter = JsonFormatter(app_log_fields,datefmt='%Y-%m-%dT%H:%M:%S')

err_log_fields = "%(asctime)s %(module)s %(funcName)s %(lineno)s %(process)s %(message)s %(ip)s"
err_formatter = JsonFormatter(err_log_fields,datefmt='%Y-%m-%dT%H:%M:%S')

crit_log_fields = "%(asctime)s %(module)s %(funcName)s %(lineno)s %(process)s %(message)s"

crit_formatter = JsonFormatter(crit_log_fields,datefmt='%Y-%m-%dT%H:%M:%S')

# setting up 3 loggers, to handle: general app diagnostics up to warning, errors in server side code, and critical events that require immediate action
app_logger = logging.getLogger("app_logger")
app_logger.setLevel(logging.INFO)
app_file_handler = RotatingFileHandler("./logs/app.log", maxBytes=5000000, backupCount=3, encoding="utf-8")
app_file_handler.setFormatter(app_formatter)
app_file_handler.setLevel(logging.INFO)
app_logger.addHandler(app_file_handler)

error_logger = logging.getLogger("err_logger")
error_logger.setLevel(logging.ERROR)
err_file_handler = RotatingFileHandler("./logs/err.log", maxBytes=5000000, backupCount=3, encoding="utf-8")
err_file_handler.setFormatter(err_formatter)
err_file_handler.setLevel(logging.ERROR)
error_logger.addHandler(err_file_handler)

critical_logger = logging.getLogger("crit_logger")
critical_logger.setLevel(logging.CRITICAL)
crit_file_handler = RotatingFileHandler("./logs/crit.log", maxBytes=5000000, backupCount=3, encoding="utf-8")
crit_file_handler.setFormatter(crit_formatter)
crit_file_handler.setLevel(logging.CRITICAL)
critical_logger.addHandler(crit_file_handler)

def app_info_log(message, email="Couldn't get email", song=None, playlist=None):
    """Used to log important, non-problematic info"""
    if current_user.is_authenticated:
        if playlist and song:
            app_logger.info(message, extra={"user": current_user.email,
                                            "song": song,
                                            "playlist": playlist, "ip": request.remote_addr})
        elif playlist and not song:
            app_logger.info(message, extra={"user": current_user.email,
                                            "song": session.get("current_song", {}).get("title", "None Selected"),
                                            "playlist": playlist, "ip": request.remote_addr})
        elif song and not playlist:
            app_logger.info(message, extra={"user": current_user.email,
                                            "song": song,
                                            "playlist": session.get("current_playlist", {}).get("name",
                                                                                                "None Selected"), "ip": request.remote_addr})
        else:
            app_logger.info(message, extra={"user": current_user.email,
                                            "song": session.get("current_song", {}).get("title", "None Selected"),
                                            "playlist": session.get("current_playlist", {}).get("name",
                                                                                                "None Selected"), "ip": request.remote_addr})
    else:
        if playlist and song:
            app_logger.info(message, extra={"user": email,
                                            "song": song,
                                            "playlist": playlist, "ip": request.remote_addr})
        elif playlist and not song:
            app_logger.info(message, extra={"user": email,
                                            "song": session.get("current_song", {}).get("title", "None Selected"),
                                            "playlist": playlist, "ip": request.remote_addr})
        elif song and not playlist:
            app_logger.info(message, extra={"user": email,
                                            "song": song,
                                            "playlist": session.get("current_playlist", {}).get("name",
                                                                                                "None Selected"), "ip": request.remote_addr})
        else:
            app_logger.info(message, extra={"user": email,
                                            "song": session.get("current_song", {}).get("title", "None Selected"),
                                            "playlist": session.get("current_playlist", {}).get("name",
                                                                                                "None Selected"), "ip": request.remote_addr})

def app_warning_log(message, email="Couldn't get email", song=None, playlist=None):
    """Used to log warnings that could lead to a security threat or problem"""
    if current_user.is_authenticated:
        if playlist and song:
            app_logger.warning(message, extra={"user": current_user.email,
                                            "song": song,
                                            "playlist": playlist, "ip": request.remote_addr})
        elif playlist and not song:
            app_logger.warning(message, extra={"user": current_user.email,
                                            "song": session.get("current_song", {}).get("title", "None Selected"),
                                            "playlist": playlist, "ip": request.remote_addr})
        elif song and not playlist:
            app_logger.warning(message, extra={"user": current_user.email,
                                            "song": song,
                                            "playlist": session.get("current_playlist", {}).get("name",
                                                                                                "None Selected"), "ip": request.remote_addr})
        else:
            app_logger.warning(message, extra={"user": current_user.email,
                                            "song": session.get("current_song", {}).get("title", "None Selected"),
                                            "playlist": session.get("current_playlist", {}).get("name",
                                                                                                "None Selected"), "ip": request.remote_addr})
    else:
        if playlist and song:
            app_logger.warning(message, extra={"user": email,
                                            "song": song,
                                            "playlist": playlist, "ip": request.remote_addr})
        elif playlist and not song:
            app_logger.warning(message, extra={"user": email,
                                            "song": session.get("current_song", {}).get("title", "None Selected"),
                                            "playlist": playlist, "ip": request.remote_addr})
        elif song and not playlist:
            app_logger.warning(message, extra={"user": email,
                                            "song": song,
                                            "playlist": session.get("current_playlist", {}).get("name",
                                                                                                "None Selected"), "ip": request.remote_addr})
        else:
            app_logger.warning(message, extra={"user": email,
                                            "song": session.get("current_song", {}).get("title", "None Selected"),
                                            "playlist": session.get("current_playlist", {}).get("name",
                                                                                                "None Selected"), "ip": request.remote_addr})