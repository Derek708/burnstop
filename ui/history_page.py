from __future__ import annotations

import json

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from models.domain import DailySummary
from ui.widgets import duration
from ui.widgets import MetricCard


class HistoryPage(QWidget):
    range_changed = Signal(int)
    export_requested = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        eyebrow = QLabel("TENDENCIAS")
        eyebrow.setObjectName("Eyebrow")
        title_box.addWidget(eyebrow)
        title = QLabel("Tu historial")
        title.setObjectName("Title")
        subtitle = QLabel("Resumen agregado; nunca contenido de ventanas")
        subtitle.setObjectName("Subtitle")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        self.range = QComboBox()
        self.range.addItem("Últimos 7 días", 7)
        self.range.addItem("Últimos 30 días", 30)
        self.range.currentIndexChanged.connect(
            lambda: self.range_changed.emit(int(self.range.currentData()))
        )
        header.addLayout(title_box)
        header.addStretch()
        export = QPushButton("Exportar CSV")
        export.setObjectName("Secondary")
        export.clicked.connect(
            lambda: self.export_requested.emit(int(self.range.currentData()))
        )
        header.addWidget(export)
        header.addWidget(self.range)
        root.addLayout(header)

        summary = QGridLayout()
        summary.setSpacing(12)
        self.total_active = MetricCard("Tiempo activo del periodo")
        self.total_breaks = MetricCard("Descansos del periodo")
        self.daily_average = MetricCard("Media activa por día")
        summary.addWidget(self.total_active, 0, 0)
        summary.addWidget(self.total_breaks, 0, 1)
        summary.addWidget(self.daily_average, 0, 2)
        root.addLayout(summary)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(
            ["Fecha", "Activo", "Descansos", "Sesión máx.", "Inicio", "Fin", "Apps principales"]
        )
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().hide()
        self.table.horizontalHeader().setStretchLastSection(True)
        root.addWidget(self.table)

    def set_history(self, summaries: list[DailySummary]) -> None:
        total_seconds = sum(item.active_seconds for item in summaries)
        total_breaks = sum(item.break_count for item in summaries)
        days_with_activity = sum(1 for item in summaries if item.active_seconds > 0)
        average = total_seconds / max(days_with_activity, 1)
        self.total_active.value.setText(duration(total_seconds))
        self.total_breaks.value.setText(str(total_breaks))
        self.daily_average.value.setText(duration(average))
        self.table.setRowCount(len(summaries))
        for row, summary in enumerate(summaries):
            try:
                apps = ", ".join(name for name, _ in json.loads(summary.top_apps)[:3])
            except (ValueError, TypeError):
                apps = "—"
            values = [
                summary.day.strftime("%d/%m/%Y"),
                duration(summary.active_seconds),
                str(summary.break_count),
                duration(summary.longest_session_seconds),
                summary.started_at.strftime("%H:%M") if summary.started_at else "—",
                summary.ended_at.strftime("%H:%M") if summary.ended_at else "—",
                apps or "—",
            ]
            for column, value in enumerate(values):
                self.table.setItem(row, column, QTableWidgetItem(value))
        self.table.resizeColumnsToContents()
