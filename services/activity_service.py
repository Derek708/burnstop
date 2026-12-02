from __future__ import annotations

import logging
import threading
from datetime import datetime

from PySide6.QtCore import QObject, QThread, Signal

from core.activity_tracker import ActivityTracker
from database.connection import Database
from models.domain import ActivitySample
from services.settings_service import SettingsService
from services.windows_activity import active_process_name, idle_seconds


class ActivityWorker(QObject):
    metrics_changed = Signal()
    error = Signal(str)
    finished = Signal()

    def __init__(self, database: Database, settings: SettingsService, interval: float = 5.0):
        super().__init__()
        self.database = database
        self.settings_service = settings
        self.interval = interval
        self.tracker = ActivityTracker(database, interval)
        self._stop_event = threading.Event()
        self._paused = threading.Event()
        self._pause_applied = False

    def run(self) -> None:
        log = logging.getLogger(__name__)
        try:
            while not self._stop_event.is_set():
                if self._paused.is_set():
                    if not self._pause_applied:
                        self.tracker.stop()
                        self.tracker.last_sample_at = None
                        self._pause_applied = True
                else:
                    self._pause_applied = False
                    settings = self.settings_service.load()
                    sample = ActivitySample(datetime.now(), active_process_name(), idle_seconds())
                    self.tracker.ingest(
                        sample,
                        settings.minimum_break_minutes * 60,
                        settings.excluded_apps,
                    )
                    self.metrics_changed.emit()
                self._stop_event.wait(self.interval)
        except Exception as exc:
            log.exception("Falló el seguimiento de actividad")
            self.error.emit(str(exc))
        finally:
            self.tracker.stop()
            self.finished.emit()

    def stop(self) -> None:
        self._stop_event.set()

    def set_paused(self, paused: bool) -> None:
        if paused:
            self._paused.set()
        else:
            self._paused.clear()


class ActivityService(QObject):
    metrics_changed = Signal()
    error = Signal(str)

    def __init__(self, database: Database, settings: SettingsService):
        super().__init__()
        self.thread = QThread()
        self.worker = ActivityWorker(database, settings)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.metrics_changed.connect(self.metrics_changed)
        self.worker.error.connect(self.error)
        self.worker.finished.connect(self.thread.quit)

    def start(self) -> None:
        if not self.thread.isRunning():
            self.thread.start()

    def pause(self, paused: bool) -> None:
        self.worker.set_paused(paused)

    def stop(self) -> None:
        self.worker.stop()
        self.thread.quit()
        self.thread.wait(7_000)
