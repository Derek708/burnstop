from datetime import date, datetime, timedelta

import pytest

from database.connection import Database
from services.settings_service import AppSettings, SettingsService


@pytest.fixture()
def database(tmp_path) -> Database:
    db = Database(tmp_path / "test.db")
    db.initialize()
    return db


def add_session(database: Database, process: str, start: datetime, minutes: int) -> int:
    session_id = database.start_session(process, "Otros", start)
    database.update_session(session_id, start + timedelta(minutes=minutes), minutes * 60)
    return session_id


def test_dashboard_totals_and_top_apps(database: Database) -> None:
    day = date(2026, 7, 19)
    start = datetime(2026, 7, 19, 9, 0)
    first = add_session(database, "code.exe", start, 40)
    database.mark_switch(first)
    add_session(database, "chrome.exe", start + timedelta(minutes=40), 20)

    metrics = database.dashboard_metrics(day, minimum_break_minutes=5)

    assert metrics.active_seconds == 60 * 60
    assert metrics.app_switches == 1
    assert metrics.top_apps == [("code.exe", 40 * 60), ("chrome.exe", 20 * 60)]
    assert metrics.day_started_at == start


def test_qualifying_break_resets_continuous_work(database: Database) -> None:
    day = date(2026, 7, 19)
    start = datetime(2026, 7, 19, 9, 0)
    add_session(database, "code.exe", start, 60)
    idle_id = database.start_idle(start + timedelta(hours=1), 60 * 60)
    database.update_idle(
        idle_id,
        start + timedelta(hours=1, minutes=10),
        duration=10 * 60,
        qualifies=True,
    )
    add_session(database, "code.exe", start + timedelta(hours=1, minutes=10), 30)

    metrics = database.dashboard_metrics(day, minimum_break_minutes=5)

    assert metrics.breaks == 1
    assert metrics.idle_seconds == 10 * 60
    assert metrics.continuous_seconds == 30 * 60
    assert metrics.longest_session_seconds == 60 * 60


def test_short_idle_does_not_reset_continuous_work(database: Database) -> None:
    day = date(2026, 7, 19)
    start = datetime(2026, 7, 19, 9, 0)
    add_session(database, "code.exe", start, 30)
    idle_id = database.start_idle(start + timedelta(minutes=30), 30 * 60)
    database.update_idle(
        idle_id, start + timedelta(minutes=33), duration=3 * 60, qualifies=False
    )
    add_session(database, "chrome.exe", start + timedelta(minutes=33), 20)

    metrics = database.dashboard_metrics(day, minimum_break_minutes=5)

    assert metrics.breaks == 0
    assert metrics.continuous_seconds == 50 * 60
    assert metrics.longest_session_seconds == 50 * 60


def test_history_includes_empty_days(database: Database) -> None:
    history = database.history(7)
    assert len(history) == 7
    assert history[0].day == date.today()
    assert history[-1].active_seconds == 0


def test_tutorial_state_is_persisted(database: Database) -> None:
    settings = SettingsService(database)
    assert settings.load().tutorial_completed is False

    settings.mark_tutorial_completed()

    assert settings.load().tutorial_completed is True


def test_settings_save_keeps_user_preferences(database: Database) -> None:
    service = SettingsService(database)
    expected = AppSettings(
        continuous_work_minutes=45,
        minimum_break_minutes=7,
        daily_limit_minutes=420,
        usual_start="09:00",
        usual_end="17:30",
        excluded_apps=("game.exe",),
        tutorial_completed=True,
    )
    service.save(expected)

    assert service.load() == expected
