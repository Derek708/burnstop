from datetime import date, datetime

from core.rules import RuleEngine
from models.domain import DashboardMetrics, RiskLevel
from services.settings_service import AppSettings


def metrics(active_minutes: int, continuous_minutes: int) -> DashboardMetrics:
    return DashboardMetrics(
        day=date(2026, 7, 19),
        active_seconds=active_minutes * 60,
        continuous_seconds=continuous_minutes * 60,
    )


def test_stable_below_limits() -> None:
    settings = AppSettings()
    value = metrics(active_minutes=120, continuous_minutes=25)
    assert RuleEngine.risk_level(value, settings) == RiskLevel.STABLE
    assert RuleEngine.evaluate(value, settings, datetime(2026, 7, 19, 12, 0)) == []


def test_continuous_work_alert_at_configured_limit() -> None:
    settings = AppSettings(continuous_work_minutes=60)
    decisions = RuleEngine.evaluate(
        metrics(active_minutes=60, continuous_minutes=60),
        settings,
        datetime(2026, 7, 19, 12, 0),
    )
    assert {decision.kind for decision in decisions} == {"continuous_work"}
    assert RuleEngine.risk_level(metrics(60, 60), settings) == RiskLevel.ATTENTION


def test_extended_session_replaces_regular_continuous_alert() -> None:
    decisions = RuleEngine.evaluate(
        metrics(active_minutes=120, continuous_minutes=120),
        AppSettings(),
        datetime(2026, 7, 19, 12, 0),
    )
    assert "extended_without_break" in {decision.kind for decision in decisions}
    assert "continuous_work" not in {decision.kind for decision in decisions}
    assert RuleEngine.risk_level(metrics(120, 120), AppSettings()) == RiskLevel.OVERLOAD


def test_daily_limit_and_outside_schedule() -> None:
    settings = AppSettings(daily_limit_minutes=480, usual_start="08:00", usual_end="18:00")
    decisions = RuleEngine.evaluate(
        metrics(active_minutes=480, continuous_minutes=20),
        settings,
        datetime(2026, 7, 19, 20, 0),
    )
    assert {decision.kind for decision in decisions} == {"daily_limit", "outside_schedule"}


def test_alerts_can_be_disabled() -> None:
    settings = AppSettings(alerts_enabled=False)
    assert RuleEngine.evaluate(metrics(900, 300), settings) == []


def test_overnight_schedule() -> None:
    assert not RuleEngine.is_outside_schedule(
        datetime(2026, 7, 19, 23, 0).time(), "22:00", "06:00"
    )
    assert RuleEngine.is_outside_schedule(
        datetime(2026, 7, 19, 12, 0).time(), "22:00", "06:00"
    )
