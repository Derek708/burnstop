from __future__ import annotations

from dataclasses import dataclass

from database.connection import Database, DEFAULT_SETTINGS


@dataclass(frozen=True, slots=True)
class AppSettings:
    continuous_work_minutes: int = 60
    minimum_break_minutes: int = 5
    daily_limit_minutes: int = 480
    usual_start: str = "08:00"
    usual_end: str = "18:00"
    alerts_enabled: bool = True
    alert_cooldown_minutes: int = 30
    excluded_apps: tuple[str, ...] = ()
    autostart: bool = False
    tutorial_completed: bool = False


class SettingsService:
    def __init__(self, database: Database):
        self.database = database

    def load(self) -> AppSettings:
        raw = {**DEFAULT_SETTINGS, **self.database.get_settings()}
        return AppSettings(
            continuous_work_minutes=self._int(raw, "continuous_work_minutes", 60, 1, 480),
            minimum_break_minutes=self._int(raw, "minimum_break_minutes", 5, 1, 120),
            daily_limit_minutes=self._int(raw, "daily_limit_minutes", 480, 30, 1440),
            usual_start=self._time(raw.get("usual_start", "08:00"), "08:00"),
            usual_end=self._time(raw.get("usual_end", "18:00"), "18:00"),
            alerts_enabled=raw.get("alerts_enabled", "true").lower() == "true",
            alert_cooldown_minutes=self._int(raw, "alert_cooldown_minutes", 30, 1, 1440),
            excluded_apps=tuple(
                item.strip().lower()
                for item in raw.get("excluded_apps", "").split(",")
                if item.strip()
            ),
            autostart=raw.get("autostart", "false").lower() == "true",
            tutorial_completed=raw.get("tutorial_completed", "false").lower() == "true",
        )

    def save(self, settings: AppSettings) -> None:
        self.database.set_settings(
            {
                "continuous_work_minutes": str(settings.continuous_work_minutes),
                "minimum_break_minutes": str(settings.minimum_break_minutes),
                "daily_limit_minutes": str(settings.daily_limit_minutes),
                "usual_start": settings.usual_start,
                "usual_end": settings.usual_end,
                "alerts_enabled": str(settings.alerts_enabled).lower(),
                "alert_cooldown_minutes": str(settings.alert_cooldown_minutes),
                "excluded_apps": ",".join(settings.excluded_apps),
                "autostart": str(settings.autostart).lower(),
                "tutorial_completed": str(settings.tutorial_completed).lower(),
            }
        )

    def mark_tutorial_completed(self) -> None:
        self.database.set_settings({"tutorial_completed": "true"})

    @staticmethod
    def _int(raw: dict[str, str], key: str, default: int, low: int, high: int) -> int:
        try:
            return min(high, max(low, int(raw.get(key, default))))
        except (TypeError, ValueError):
            return default

    @staticmethod
    def _time(value: str, default: str) -> str:
        try:
            hour, minute = (int(part) for part in value.split(":"))
            if 0 <= hour <= 23 and 0 <= minute <= 59:
                return f"{hour:02d}:{minute:02d}"
        except (TypeError, ValueError):
            pass
        return default
