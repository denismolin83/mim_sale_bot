"""Logging configuration."""

import logging


def setup_logging(level: str) -> None:
    """Configure root logger for application services."""
    logging.basicConfig(
        level=level.upper(),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
