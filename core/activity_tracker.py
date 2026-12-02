from __future__ import annotations

import logging
from datetime import datetime, timedelta

from database.connection import Database
from models.domain import ActivitySample


class ActivityTracker:
    """Converts privacy-preserving process/idle samples into durable sessions."""

    def __init__(self, database: Database, sample_interval: float = 5.0):
        self.database = database
        self.sample_interval = sample_interval
        self.log = logging.getLogger(__name__)
        self.session_id: int | None = None
        self.session_process: str | None = None
        self.session_started_at: datetime | None = None
        self.session_active_seconds = 0.0
        self.idle_id: int | None = None
        self.idle_started_at: datetime | None = None
        self.worked_since_break = 0.0
        self.last_sample_at: datetime | None = None
        self.is_idle = False

    def ingest(
        self,
        sample: ActivitySample,
        minimum_break_seconds: float,
        excluded_apps: tuple[str, ...] = (),
    ) -> None:
        process = (sample.process_name or "unknown.exe").lower()
        delta = self._delta(sample.captured_at)
        idle_now = sample.idle_seconds >= minimum_break_seconds
        excluded = process in excluded_apps

        if idle_now:
            if not self.is_idle:
                idle_start = sample.captured_at - timedelta(seconds=sample.idle_seconds)
                self._close_session(idle_start)
                self.idle_started_at = idle_start
                self.idle_id = self.database.start_idle(idle_start, self.worked_since_break)
                self.is_idle = True
            self._persist_idle(sample.captured_at, minimum_break_seconds)
            self.last_sample_at = sample.captured_at
            return

        if self.is_idle:
            self._persist_idle(sample.captured_at, minimum_break_seconds)
            self.is_idle = False
            self.idle_id = None
            self.idle_started_at = None
            self.worked_since_break = 0.0

        if excluded:
            self._close_session(sample.captured_at)
            self.last_sample_at = sample.captured_at
            return

        if self.session_process != process:
            previous = self.session_id
            self._close_session(sample.captured_at)
            if previous is not None:
                self.database.mark_switch(previous)
            self._open_session(process, sample.captured_at)

        self.session_active_seconds += delta
        self.worked_since_break += delta
        if self.session_id is not None:
            self.database.update_session(
                self.session_id, sample.captured_at, self.session_active_seconds
            )
        self.last_sample_at = sample.captured_at

    def stop(self, at: datetime | None = None) -> None:
        at = at or datetime.now()
        self._close_session(at)
        if self.is_idle:
            self._persist_idle(at, 0)

    def _delta(self, now: datetime) -> float:
        if self.last_sample_at is None:
            return 0.0
        elapsed = max(0.0, (now - self.last_sample_at).total_seconds())
        return min(elapsed, self.sample_interval * 3)

    def _open_session(self, process: str, at: datetime) -> None:
        category = self.database.category_for(process)
        self.database.upsert_application(process, category)
        self.session_id = self.database.start_session(process, category, at)
        self.session_process = process
        self.session_started_at = at
        self.session_active_seconds = 0.0

    def _close_session(self, at: datetime) -> None:
        if self.session_id is not None:
            self.database.update_session(self.session_id, at, self.session_active_seconds)
        self.session_id = None
        self.session_process = None
        self.session_started_at = None
        self.session_active_seconds = 0.0

    def _persist_idle(self, at: datetime, minimum_break_seconds: float) -> None:
        if self.idle_id is None or self.idle_started_at is None:
            return
        duration = max(0.0, (at - self.idle_started_at).total_seconds())
        self.database.update_idle(
            self.idle_id, at, duration, duration >= minimum_break_seconds
        )
