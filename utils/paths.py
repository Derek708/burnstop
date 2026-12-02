from __future__ import annotations

import os
from pathlib import Path


def app_data_dir() -> Path:
    base = Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    path = base / "Burnstop"
    path.mkdir(parents=True, exist_ok=True)
    return path
