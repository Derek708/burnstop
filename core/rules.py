from __future__ import annotations

from datetime import datetime, time

from models.domain import AlertDecision, DashboardMetrics, RiskLevel
from services.settings_service import AppSettings


class RuleEngine:
    """Simple, deterministic fatigue-prevention rules; never a medical assessment."""

    @staticmethod
    def risk_level(metrics: DashboardMetrics, settings: AppSettings) -> RiskLevel:
        continuous_ratio = metrics.continuous_seconds / max(
            settings.continuous_work_minutes * 60, 1
        )
        daily_ratio = metrics.active_seconds / max(settings.daily_limit_minutes * 60, 1)
        if continuous_ratio >= 2 or daily_ratio >= 1.15:
            return RiskLevel.OVERLOAD
        if continuous_ratio >= 1 or daily_ratio >= 0.85:
            return RiskLevel.ATTENTION
        return RiskLevel.STABLE

    @staticmethod
    def evaluate(
        metrics: DashboardMetrics,
        settings: AppSettings,
        now: datetime | None = None,
    ) -> list[AlertDecision]:
        if not settings.alerts_enabled:
            return []
        now = now or datetime.now()
        alerts: list[AlertDecision] = []
        continuous_minutes = metrics.continuous_seconds / 60
        if settings.continuous_work_minutes <= continuous_minutes < 120:
            alerts.append(
                AlertDecision(
                    "continuous_work",
                    "Es buen momento para parar",
                    f"Llevas {int(continuous_minutes)} min de actividad sin un descanso suficiente.",
                )
            )
        if continuous_minutes >= 120:
            alerts.append(
                AlertDecision(
                    "extended_without_break",
                    "Sesión prolongada",
                    "Has superado 120 min sin un descanso suficiente. Considera desconectar unos minutos.",
                )
            )
        active_minutes = metrics.active_seconds / 60
        if active_minutes >= settings.daily_limit_minutes:
            alerts.append(
                AlertDecision(
                    "daily_limit",
                    "Límite diario alcanzado",
                    f"Hoy acumulas {active_minutes / 60:.1f} h de actividad.",
                )
            )
        if metrics.active_seconds >= 60 and RuleEngine.is_outside_schedule(
            now.time(), settings.usual_start, settings.usual_end
        ):
            alerts.append(
                AlertDecision(
                    "outside_schedule",
                    "Fuera de tu horario habitual",
                    f"Tu horario configurado es {settings.usual_start}–{settings.usual_end}.",
                )
            )
        return alerts

    @staticmethod
    def is_outside_schedule(current: time, start: str, end: str) -> bool:
        start_time = time.fromisoformat(start)
        end_time = time.fromisoformat(end)
        if start_time <= end_time:
            return current < start_time or current > end_time
        return end_time < current < start_time
