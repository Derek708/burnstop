from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from utils.paths import app_data_dir


def configure_logging() -> None:
    log_path = app_data_dir() / "burnstop.log"
    handler = RotatingFileHandler(
        log_path, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    )
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.handlers.clear()
    root.addHandler(handler)
