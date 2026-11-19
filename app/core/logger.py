# =============================================================================
#  Filename: app/core/logger.py
#
#  Short Description: Centralized structured logging setup using loguru.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Structured logging configuration using loguru."""

import sys

from loguru import logger


def setup_logger(debug: bool = False) -> None:
    """Configures structured logging for stdout.

    Args:
        debug: Whether to emit debug-level log records.
    """
    logger.remove()
    log_level: str = "DEBUG" if debug else "INFO"
    logger.add(
        sys.stdout,
        level=log_level,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        ),
        colorize=True,
    )


# Default initialization
setup_logger(debug=False)
