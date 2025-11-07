import logging
import sys

from app.utils.config import settings

# Basic logging setup. For production usage, consider structlog or loguru for richer context.
# TODO: Enhance logging format and handlers (file logging, JSON for aggregation systems, etc.)

_LOGGER_CACHE = {}


def _configure_root(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        stream=sys.stdout,
    )


def get_logger(name: str) -> logging.Logger:
    if name in _LOGGER_CACHE:
        return _LOGGER_CACHE[name]
    _configure_root(settings.LOG_LEVEL)
    logger = logging.getLogger(name)
    _LOGGER_CACHE[name] = logger
    return logger
