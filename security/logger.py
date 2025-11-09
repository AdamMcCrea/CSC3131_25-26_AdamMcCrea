import logging
from logging.handlers import RotatingFileHandler


from pythonjsonlogger.json import JsonFormatter

TODO:
# SET UP ELK STACK TO LOG TO ELK STACK WITH DOCKER

# creating formats so logs can be processed by JSON
app_log_fields = ['asctime', 'levelname', 'module', 'funcName', 'process', 'message', 'user', 'song', 'playlist']
app_formatter = JsonFormatter(
    ' '.join(f'({field})' for field in app_log_fields),
    datefmt='%Y-%m-%dT%H:%M:%S'
)

err_log_fields = [
    'asctime', 'module', 'funcName', 'lineno', 'process', 'message'
]
err_formatter = JsonFormatter(
    ' '.join(f'({field})' for field in err_log_fields),
    datefmt='%Y-%m-%dT%H:%M:%S'
)

crit_log_fields = [
    'asctime', 'module', 'funcName', 'lineno', 'process', 'message'
]
crit_formatter = JsonFormatter(
    ' '.join(f'({field})' for field in crit_log_fields),
    datefmt='%Y-%m-%dT%H:%M:%S'
)

# setting up 3 loggers, to handle: general app diagnostics up to warning, errors in server side code, and critical events that require immediate action
app_logger = logging.getLogger("app_logger")
app_logger.setLevel(logging.WARNING)
app_file_handler = RotatingFileHandler("logs/app.log", maxBytes=5000000, backupCount=3, encoding="utf-8")
app_file_handler.setFormatter(app_formatter)
app_file_handler.setLevel(logging.WARNING)

error_logger = logging.getLogger("err_logger")
error_logger.setLevel(logging.ERROR)
err_file_handler = RotatingFileHandler("logs/err.log", maxBytes=5000000, backupCount=3, encoding="utf-8")
err_file_handler.setFormatter(err_formatter)
err_file_handler.setLevel(logging.ERROR)

critical_logger = logging.getLogger("crit_logger")
critical_logger.setLevel(logging.CRITICAL)
crit_file_handler = RotatingFileHandler("logs/crit.log", maxBytes=5000000, backupCount=3, encoding="utf-8")
crit_file_handler.setFormatter(crit_formatter)
crit_file_handler.setLevel(logging.CRITICAL)

