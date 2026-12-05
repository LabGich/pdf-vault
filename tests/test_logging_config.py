
"""Tests for PDF Vault logging configuration."""

import logging
from pathlib import Path

from pdf_vault.config import APP_NAME
from pdf_vault.utils.logging_config import (
    BACKUP_COUNT,
    LOG_FILE_NAME,
    MAX_LOG_SIZE,
    configure_logging,
)


def test_logging_creates_directory(tmp_path: Path) -> None:
    log_directory = tmp_path / "logs"

    logger = configure_logging(log_directory)

    try:
        assert log_directory.exists()
        assert logger.name == APP_NAME
    finally:
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            handler.close()


def test_logging_creates_log_file(tmp_path: Path) -> None:
    logger = configure_logging(tmp_path)

    try:
        logger.info("Test log message")

        for handler in logger.handlers:
            handler.flush()

        log_file = tmp_path / LOG_FILE_NAME

        assert log_file.exists()
        assert "Test log message" in log_file.read_text(encoding="utf-8")
    finally:
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            handler.close()


def test_logging_uses_rotating_file_handler(
    tmp_path: Path,
) -> None:
    from logging.handlers import RotatingFileHandler

    logger = configure_logging(tmp_path)

    try:
        handlers = [
            handler
            for handler in logger.handlers
            if isinstance(handler, RotatingFileHandler)
        ]

        assert len(handlers) == 1
        assert handlers[0].maxBytes == MAX_LOG_SIZE
        assert handlers[0].backupCount == BACKUP_COUNT
    finally:
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            handler.close()


def test_logging_does_not_propagate(tmp_path: Path) -> None:
    logger = configure_logging(tmp_path)

    try:
        assert logger.propagate is False
    finally:
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            handler.close()


def test_logging_configuration_does_not_duplicate_handlers(
    tmp_path: Path,
) -> None:
    first_logger = configure_logging(tmp_path)
    first_handler = first_logger.handlers[0]

    second_logger = configure_logging(tmp_path)

    try:
        assert first_logger is second_logger
        assert len(second_logger.handlers) == 1
        assert second_logger.handlers[0] is not first_handler
    finally:
        for handler in second_logger.handlers[:]:
            second_logger.removeHandler(handler)
            handler.close()


def test_logging_level_is_info(tmp_path: Path) -> None:
    logger = configure_logging(tmp_path)

    try:
        assert logger.level == logging.INFO
    finally:
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            handler.close()
