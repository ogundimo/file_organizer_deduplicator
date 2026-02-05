import logging
import os
from logging.handlers import RotatingFileHandler


def configure_logging(log_directory, log_name="app.log"):
    """Configure logging to file and console."""
    if not log_directory:
        raise ValueError("Log directory is required.")

    os.makedirs(log_directory, exist_ok=True)
    log_path = os.path.join(log_directory, log_name)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    for handler in list(root_logger.handlers):
        root_logger.removeHandler(handler)

    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s: %(message)s"
    )

    file_handler = RotatingFileHandler(log_path, maxBytes=1_000_000, backupCount=3)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    return log_path
