from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from models.domain import DashboardMetrics, RiskLevel
from services.settings_service import AppSettings
from ui.widgets import MetricCard, duration


class DashboardPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)

        eyebrow = QLabel("HOY · ACTUALIZACIÓN AUTOMÁTICA")
        eyebrow.setObjectName("Eyebrow")
        title = QLabel("Tu jornada, de un vistazo")
        title.setObjectName("Title")
        subtitle = QLabel("Burnstop mide tiempos, no contenido. Todo permanece en este equipo.")
        subtitle.setObjectName("Subtitle")
        root.addWidget(eyebrow)
        root.addWidget(title)
        root.addWidget(subtitle)

        status = QFrame()
        status.setObjectName("Card")
        status_layout = QHBoxLayout(status)
        status_layout.setContentsMargins(18, 14, 18, 14)
        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("color:#10b981; font-size:24px")
        self.status_label = QLabel("Estable")
        self.status_label.setStyleSheet("font-size:17px; font-weight:700")
        self.status_help = QLabel("Tus métricas están dentro de los límites configurados.")
        self.status_help.setObjectName("Subtitle")
        status_layout.addWidget(self.status_dot)
        status_layout.addWidget(self.status_label)
        status_layout.addWidget(self.status_help, 1)
        root.addWidget(status)

        progress_card = QFrame()
        progress_card.setObjectName("AccentCard")
        progress_layout = QVBoxLayout(progress_card)
        progress_layout.setContentsMargins(18, 15, 18, 15)
        progress_header = QHBoxLayout()
        progress_title = QLabel("Próximo descanso")
        progress_title.setObjectName("SectionTitle")
        self.break_message = QLabel("Calculando…")
        self.break_message.setObjectName("Subtitle")
        progress_header.addWidget(progress_title)
        progress_header.addStretch()
        progress_header.addWidget(self.break_message)
        self.break_progress = QProgressBar()
        self.break_progress.setRange(0, 100)
        self.break_progress.setTextVisible(False)
        progress_layout.addLayout(progress_header)
        progress_layout.addWidget(self.break_progress)
        root.addWidget(progress_card)

        grid = QGridLayout()
        grid.setSpacing(12)
        self.active = MetricCard("Tiempo activo", help_text="Tiempo usando aplicaciones mientras estabas presente.")
        self.idle = MetricCard("Tiempo inactivo", help_text="Tiempo sin usar teclado ni ratón.")
        self.continuous = MetricCard("Trabajo seguido", help_text="Tiempo activo desde el último descanso válido.")
        self.breaks = MetricCard("Descansos válidos", help_text="Pausas que alcanzaron la duración mínima configurada.")
        self.switches = MetricCard("Cambios de aplicación", help_text="Veces que cambiaste de una aplicación a otra.")
        self.started = MetricCard("Inicio de jornada", help_text="Hora de la primera actividad registrada hoy.")
        for index, card in enumerate(
            [self.active, self.idle, self.continuous, self.breaks, self.switches, self.started]
        ):
            grid.addWidget(card, index // 3, index % 3)
        root.addLayout(grid)

        apps_card = QFrame()
        apps_card.setObjectName("Card")
        apps_layout = QVBoxLayout(apps_card)
        apps_layout.setContentsMargins(18, 16, 18, 16)
        apps_layout.addWidget(QLabel("Aplicaciones más utilizadas"))
        self.app_rows: list[tuple[QLabel, QProgressBar, QLabel]] = []
        for _ in range(5):
            row = QHBoxLayout()
            name = QLabel("—")
            name.setMinimumWidth(150)
            bar = QProgressBar()
            bar.setTextVisible(False)
            value = QLabel("0 min")
            value.setMinimumWidth(70)
            value.setAlignment(Qt.AlignmentFlag.AlignRight)
            row.addWidget(name)
            row.addWidget(bar, 1)
            row.addWidget(value)
            apps_layout.addLayout(row)
            self.app_rows.append((name, bar, value))
        root.addWidget(apps_card)
        root.addStretch()

    def update_metrics(
        self, metrics: DashboardMetrics, settings: AppSettings, level: RiskLevel
    ) -> None:
        self.active.value.setText(duration(metrics.active_seconds))
        self.idle.value.setText(duration(metrics.idle_seconds))
        self.continuous.value.setText(duration(metrics.continuous_seconds))
        self.breaks.value.setText(str(metrics.breaks))
        self.switches.value.setText(str(metrics.app_switches))
        self.started.value.setText(
            metrics.day_started_at.strftime("%H:%M") if metrics.day_started_at else "—"
        )
        limit_seconds = max(settings.continuous_work_minutes * 60, 1)
        progress = min(100, int(metrics.continuous_seconds / limit_seconds * 100))
        self.break_progress.setValue(progress)
        remaining = max(0, limit_seconds - metrics.continuous_seconds)
        if remaining > 0:
            self.break_message.setText(f"Te quedan {duration(remaining)}")
        else:
            self.break_message.setText("Toca hacer una pausa")
        status_map = {
            RiskLevel.STABLE: ("Estable", "#10b981", "Tus métricas están dentro de los límites configurados."),
            RiskLevel.ATTENTION: ("Atención", "#f59e0b", "Te acercas a uno de tus límites. Valora hacer una pausa."),
            RiskLevel.OVERLOAD: ("Sobrecarga", "#f43f5e", "Has superado un límite configurado. Prioriza un descanso."),
        }
        text, color, help_text = status_map[level]
        self.status_label.setText(text)
        self.status_dot.setStyleSheet(f"color:{color}; font-size:24px")
        self.status_help.setText(help_text)

        maximum = max(1.0, max((seconds for _, seconds in metrics.top_apps), default=0.0))
        for index, row in enumerate(self.app_rows):
            name, bar, value = row
            if index < len(metrics.top_apps):
                process, seconds = metrics.top_apps[index]
                name.setText(process)
                bar.setValue(int(seconds / maximum * 100))
                value.setText(duration(seconds))
            else:
                name.setText("—")
                bar.setValue(0)
                value.setText("0 min")
