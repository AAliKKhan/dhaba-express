"""Send logs to a file, so they do not mix with the program's own output."""
import logging
from logging.handlers import RotatingFileHandler

from dhaba import config


def setup_logging() -> None:
    handler = RotatingFileHandler(
        config.LOG_FILE, maxBytes=500_000, backupCount=3, encoding="utf-8"
    )
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[handler],
    )
    logging.getLogger("httpx2").setLevel(logging.WARNING)
