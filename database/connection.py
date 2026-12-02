from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Iterator

from models.domain import DashboardMetrics, DailySummary


DEFAULT_SETTINGS = {
    "continuous_work_minutes": "60",
    "minimum_break_minutes": "5",
    "daily_limit_minutes": "480",
    "usual_start": "08:00",
    "usual_end": "18:00",
    "alerts_enabled": "true",
    "alert_cooldown_minutes": "30",
    "excluded_apps": "",
    "autostart": "false",
    "tutorial_completed": "false",
}

DEFAULT_CATEGORIES = {
    "code.exe": "Desarrollo",
    "devenv.exe": "Desarrollo",
    "pycharm64.exe": "Desarrollo",
    "idea64.exe": "Desarrollo",
    "chrome.exe": "Navegación",
    "msedge.exe": "Navegación",
    "firefox.exe": "Navegación",
    "slack.exe": "Comunicación",
    "teams.exe": "Comunicación",
    "discord.exe": "Comunicación",
    "figma.exe": "Diseño",
    "photoshop.exe": "Diseño",
    "winword.exe": "Productividad",
    "excel.exe": "Productividad",
    "powerpnt.exe": "Productividad",
    "spotify.exe": "Entretenimiento",
    "vlc.exe": "Entretenimiento",
}


class Database:
    def __init__(self, path: Path | str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connect() as db:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS schema_version (
                    version INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS app_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    process_name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    ended_at TEXT NOT NULL,
                    active_seconds REAL NOT NULL DEFAULT 0,
                    idle_seconds REAL NOT NULL DEFAULT 0,
                    switch_count INTEGER NOT NULL DEFAULT 0
                );
                CREATE INDEX IF NOT EXISTS idx_app_sessions_started
                    ON app_sessions(started_at);
                CREATE TABLE IF NOT EXISTS idle_periods (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    started_at TEXT NOT NULL,
                    ended_at TEXT NOT NULL,
                    duration_seconds REAL NOT NULL DEFAULT 0,
                    worked_since_previous_break REAL NOT NULL DEFAULT 0,
                    qualifies_as_break INTEGER NOT NULL DEFAULT 0
                );
                CREATE INDEX IF NOT EXISTS idx_idle_periods_started
                    ON idle_periods(started_at);
                CREATE TABLE IF NOT EXISTS daily_summaries (
                    day TEXT PRIMARY KEY,
                    active_seconds REAL NOT NULL,
                    idle_seconds REAL NOT NULL,
                    break_count INTEGER NOT NULL,
                    longest_session_seconds REAL NOT NULL,
                    app_switches INTEGER NOT NULL,
                    started_at TEXT,
                    ended_at TEXT,
                    top_apps TEXT NOT NULL DEFAULT '[]',
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS applications (
                    process_name TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    excluded INTEGER NOT NULL DEFAULT 0,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS alerts_shown (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    alert_type TEXT NOT NULL,
                    shown_at TEXT NOT NULL,
                    details TEXT
                );
                CREATE INDEX IF NOT EXISTS idx_alerts_type_time
                    ON alerts_shown(alert_type, shown_at);
                """
            )
            if db.execute("SELECT COUNT(*) FROM schema_version").fetchone()[0] == 0:
                db.execute("INSERT INTO schema_version(version) VALUES (1)")
            db.executemany(
                "INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)",
                DEFAULT_SETTINGS.items(),
            )
            now = datetime.now().isoformat()
            db.executemany(
                "INSERT OR IGNORE INTO applications(process_name, category, updated_at) "
                "VALUES (?, ?, ?)",
                [(name, category, now) for name, category in DEFAULT_CATEGORIES.items()],
            )

    def get_settings(self) -> dict[str, str]:
        with self.connect() as db:
            return {row["key"]: row["value"] for row in db.execute("SELECT key, value FROM settings")}

    def set_settings(self, values: dict[str, str]) -> None:
        with self.connect() as db:
            db.executemany(
                "INSERT INTO settings(key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                values.items(),
            )

    def category_for(self, process_name: str) -> str:
        with self.connect() as db:
            row = db.execute(
                "SELECT category FROM applications WHERE process_name = ?",
                (process_name.lower(),),
            ).fetchone()
        return row[0] if row else "Otros"

    def upsert_application(self, process_name: str, category: str) -> None:
        with self.connect() as db:
            db.execute(
                "INSERT INTO applications(process_name, category, updated_at) VALUES (?, ?, ?) "
                "ON CONFLICT(process_name) DO UPDATE SET category=excluded.category, "
                "updated_at=excluded.updated_at",
                (process_name.lower(), category, datetime.now().isoformat()),
            )

    def list_applications(self) -> list[tuple[str, str]]:
        with self.connect() as db:
            return [(r[0], r[1]) for r in db.execute(
                "SELECT process_name, category FROM applications ORDER BY process_name"
            )]

    def start_session(self, process_name: str, category: str, at: datetime) -> int:
        with self.connect() as db:
            cursor = db.execute(
                "INSERT INTO app_sessions(process_name, category, started_at, ended_at) "
                "VALUES (?, ?, ?, ?)",
                (process_name, category, at.isoformat(), at.isoformat()),
            )
            return int(cursor.lastrowid)

    def update_session(self, session_id: int, ended_at: datetime, active_seconds: float) -> None:
        with self.connect() as db:
            db.execute(
                "UPDATE app_sessions SET ended_at=?, active_seconds=? WHERE id=?",
                (ended_at.isoformat(), max(0, active_seconds), session_id),
            )

    def mark_switch(self, session_id: int) -> None:
        with self.connect() as db:
            db.execute(
                "UPDATE app_sessions SET switch_count=switch_count+1 WHERE id=?", (session_id,)
            )

    def start_idle(self, at: datetime, worked_seconds: float) -> int:
        with self.connect() as db:
            cursor = db.execute(
                "INSERT INTO idle_periods(started_at, ended_at, worked_since_previous_break) "
                "VALUES (?, ?, ?)",
                (at.isoformat(), at.isoformat(), max(0, worked_seconds)),
            )
            return int(cursor.lastrowid)

    def update_idle(self, idle_id: int, ended_at: datetime, duration: float, qualifies: bool) -> None:
        with self.connect() as db:
            db.execute(
                "UPDATE idle_periods SET ended_at=?, duration_seconds=?, qualifies_as_break=? "
                "WHERE id=?",
                (ended_at.isoformat(), max(0, duration), int(qualifies), idle_id),
            )

    def last_alert_at(self, kind: str) -> datetime | None:
        with self.connect() as db:
            row = db.execute(
                "SELECT shown_at FROM alerts_shown WHERE alert_type=? "
                "ORDER BY shown_at DESC LIMIT 1",
                (kind,),
            ).fetchone()
        return datetime.fromisoformat(row[0]) if row else None

    def record_alert(self, kind: str, details: str = "") -> None:
        with self.connect() as db:
            db.execute(
                "INSERT INTO alerts_shown(alert_type, shown_at, details) VALUES (?, ?, ?)",
                (kind, datetime.now().isoformat(), details),
            )

    def dashboard_metrics(self, day: date | None = None, minimum_break_minutes: int = 5) -> DashboardMetrics:
        day = day or date.today()
        start = datetime.combine(day, datetime.min.time())
        end = start + timedelta(days=1)
        with self.connect() as db:
            sessions = db.execute(
                "SELECT process_name, started_at, ended_at, active_seconds, switch_count "
                "FROM app_sessions WHERE started_at>=? AND started_at<? ORDER BY started_at",
                (start.isoformat(), end.isoformat()),
            ).fetchall()
            idle = db.execute(
                "SELECT started_at, ended_at, duration_seconds, qualifies_as_break "
                "FROM idle_periods WHERE started_at>=? AND started_at<? ORDER BY started_at",
                (start.isoformat(), end.isoformat()),
            ).fetchall()

        metrics = DashboardMetrics(day=day)
        if sessions:
            metrics.active_seconds = sum(float(r["active_seconds"]) for r in sessions)
            metrics.app_switches = sum(int(r["switch_count"]) for r in sessions)
            metrics.day_started_at = datetime.fromisoformat(sessions[0]["started_at"])
            metrics.day_ended_at = datetime.fromisoformat(sessions[-1]["ended_at"])
            app_totals: dict[str, float] = {}
            for row in sessions:
                app_totals[row["process_name"]] = app_totals.get(row["process_name"], 0) + float(row["active_seconds"])
            metrics.top_apps = sorted(app_totals.items(), key=lambda item: item[1], reverse=True)[:5]
        cutoff = minimum_break_minutes * 60
        metrics.idle_seconds = sum(float(r["duration_seconds"]) for r in idle)
        metrics.breaks = sum(
            1 for r in idle if float(r["duration_seconds"]) >= cutoff
        )
        qualifying_ends = [
            datetime.fromisoformat(r["ended_at"])
            for r in idle
            if float(r["duration_seconds"]) >= cutoff
        ]
        if sessions:
            continuous_start = qualifying_ends[-1] if qualifying_ends else metrics.day_started_at
            if continuous_start:
                metrics.continuous_seconds = sum(
                    float(r["active_seconds"])
                    for r in sessions
                    if datetime.fromisoformat(r["ended_at"]) >= continuous_start
                )
            segments: list[float] = []
            segment = 0.0
            breaks_by_end = iter(qualifying_ends)
            next_break = next(breaks_by_end, None)
            for row in sessions:
                row_start = datetime.fromisoformat(row["started_at"])
                while next_break and next_break <= row_start:
                    segments.append(segment)
                    segment = 0.0
                    next_break = next(breaks_by_end, None)
                segment += float(row["active_seconds"])
            segments.append(segment)
            metrics.longest_session_seconds = max(segments, default=0)
        return metrics

    def refresh_daily_summary(self, day: date, minimum_break_minutes: int = 5) -> DailySummary:
        m = self.dashboard_metrics(day, minimum_break_minutes)
        summary = DailySummary(
            day=day,
            active_seconds=m.active_seconds,
            idle_seconds=m.idle_seconds,
            break_count=m.breaks,
            longest_session_seconds=m.longest_session_seconds,
            app_switches=m.app_switches,
            started_at=m.day_started_at,
            ended_at=m.day_ended_at,
            top_apps=json.dumps(m.top_apps, ensure_ascii=False),
        )
        with self.connect() as db:
            db.execute(
                """INSERT INTO daily_summaries(
                    day, active_seconds, idle_seconds, break_count,
                    longest_session_seconds, app_switches, started_at, ended_at,
                    top_apps, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(day) DO UPDATE SET
                    active_seconds=excluded.active_seconds,
                    idle_seconds=excluded.idle_seconds,
                    break_count=excluded.break_count,
                    longest_session_seconds=excluded.longest_session_seconds,
                    app_switches=excluded.app_switches,
                    started_at=excluded.started_at,
                    ended_at=excluded.ended_at,
                    top_apps=excluded.top_apps,
                    updated_at=excluded.updated_at""",
                (
                    day.isoformat(), summary.active_seconds, summary.idle_seconds,
                    summary.break_count, summary.longest_session_seconds,
                    summary.app_switches,
                    summary.started_at.isoformat() if summary.started_at else None,
                    summary.ended_at.isoformat() if summary.ended_at else None,
                    summary.top_apps, datetime.now().isoformat(),
                ),
            )
        return summary

    def history(self, days: int, minimum_break_minutes: int = 5) -> list[DailySummary]:
        today = date.today()
        summaries = [
            self.refresh_daily_summary(today - timedelta(days=offset), minimum_break_minutes)
            for offset in range(days)
        ]
        return summaries
