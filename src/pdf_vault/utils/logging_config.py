
"""Logging configuration for PDF Vault."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from pdf_vault.config import APP_NAME, LOG_DIR

LOG_FILE_NAME = "pdf_vault.log"
MAX_LOG_SIZE = 5 * 1024 * 1024  # 5 MB
BACKUP_COUNT = 3

LOG_FORMAT = (
    "%(asctime)s | %(levelname)s | "
    "%(name)s | %(message)s"
)

DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def configure_logging(
    log_directory: str | Path | None = None,
) -> logging.Logger:
    """Configure application-wide rotating file logging."""
    directory = Path(log_directory) if log_directory else LOG_DIR

    try:
        directory.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise OSError(
            "Unable to initialize the application logging directory."
        ) from error

    log_file = directory / LOG_FILE_NAME

    logger = logging.getLogger(APP_NAME)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Avoid adding duplicate handlers if configuration is called again.
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    file_handler = RotatingFileHandler(
        filename=log_file,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )

    formatter = logging.Formatter(
        fmt=LOG_FORMAT,
        datefmt=DATE_FORMAT,
    )

    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)

    logger.addHandler(file_handler)

    return logger
