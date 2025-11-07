import logging
from logging.handlers import RotatingFileHandler

formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - user=%(user)s - amount=%(amount)s - %(message)s"
    )

# setting up 3 loggers, to handle: general app diagnostics up to warning, errors in server side code, and critical events that require immediate action
app_logger = logging.getLogger("logger")
app_logger.setLevel(logging.WARNING)
app_file_handler = RotatingFileHandler("logs/app.log", maxBytes=5000000, backupCount=3, encoding="utf-8")
app_file_handler.setFormatter(formatter)
app_file_handler.setLevel(logging.WARNING)

error_logger = logging.getLogger("logger")
error_logger.setLevel(logging.ERROR)
err_file_handler = RotatingFileHandler("logs/err.log", maxBytes=5000000, backupCount=3, encoding="utf-8")
err_file_handler.setFormatter(formatter)
err_file_handler.setLevel(logging.ERROR)

critical_logger = logging.getLogger("logger")
critical_logger.setLevel(logging.CRITICAL)
crit_file_handler = RotatingFileHandler("logs/crit.log", maxBytes=5000000, backupCount=3, encoding="utf-8")
crit_file_handler.setFormatter(formatter)
crit_file_handler.setLevel(logging.CRITICAL)

