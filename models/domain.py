from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import StrEnum


class RiskLevel(StrEnum):
    STABLE = "stable"
    ATTENTION = "attention"
    OVERLOAD = "overload"


@dataclass(slots=True)
class ActivitySample:
    captured_at: datetime
    process_name: str
    idle_seconds: float


@dataclass(slots=True)
class DashboardMetrics:
    day: date
    active_seconds: float = 0
    idle_seconds: float = 0
    continuous_seconds: float = 0
    longest_session_seconds: float = 0
    breaks: int = 0
    app_switches: int = 0
    day_started_at: datetime | None = None
    day_ended_at: datetime | None = None
    top_apps: list[tuple[str, float]] = field(default_factory=list)


@dataclass(slots=True)
class DailySummary:
    day: date
    active_seconds: float
    idle_seconds: float
    break_count: int
    longest_session_seconds: float
    app_switches: int
    started_at: datetime | None
    ended_at: datetime | None
    top_apps: str


@dataclass(frozen=True, slots=True)
class AlertDecision:
    kind: str
    title: str
    message: str
