"""Centralized logging configuration for the Sales Performance ETL pipeline."""

import logging
import sys
from pathlib import Path


def get_logger(
    name: str,
    log_level: str = "INFO",
    log_file: Path | str | None = None,
) -> logging.Logger:
    """Create or retrieve a configured logger with console and optional file handlers.

    Args:
        name: Logger name (typically ``__name__``).
        log_level: Logging threshold (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        log_file: Optional path to write structured log records.

    Returns:
        Configured ``logging.Logger`` instance.
    """
    logger = logging.getLogger(name)
    level = getattr(logging, log_level.upper(), logging.INFO)
    logger.setLevel(level)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    if log_file is not None:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    logger.propagate = False
    return logger
