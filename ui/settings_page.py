from __future__ import annotations

from PySide6.QtCore import Qt, QTime, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTimeEdit,
    QVBoxLayout,
    QWidget,
)

from database.connection import Database
from services.settings_service import AppSettings


CATEGORIES = [
    "Desarrollo", "Navegación", "Comunicación", "Diseño",
    "Productividad", "Entretenimiento", "Otros",
]


class SettingsPage(QWidget):
    saved = Signal(AppSettings)

    def __init__(self, database: Database, parent=None):
        super().__init__(parent)
        self.database = database
        self.current_settings = AppSettings()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content = QWidget()
        root = QVBoxLayout(content)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)
        eyebrow = QLabel("PERSONALIZA TU RITMO")
        eyebrow.setObjectName("Eyebrow")
        title = QLabel("Configuración sencilla")
        title.setObjectName("Title")
        subtitle = QLabel("Empieza con un perfil recomendado o ajusta cada límite a tu forma de trabajar.")
        subtitle.setObjectName("Subtitle")
        root.addWidget(eyebrow)
        root.addWidget(title)
        root.addWidget(subtitle)

        presets = QFrame()
        presets.setObjectName("AccentCard")
        preset_layout = QHBoxLayout(presets)
        preset_text = QVBoxLayout()
        preset_heading = QLabel("Perfil rápido")
        preset_heading.setObjectName("SectionTitle")
        preset_help = QLabel("Puedes modificar cualquier valor después de aplicar un perfil.")
        preset_help.setObjectName("Subtitle")
        preset_text.addWidget(preset_heading)
        preset_text.addWidget(preset_help)
        self.preset = QComboBox()
        self.preset.addItem("Equilibrado (recomendado)", "balanced")
        self.preset.addItem("Pausas frecuentes", "gentle")
        self.preset.addItem("Concentración larga", "focus")
        apply_preset = QPushButton("Aplicar perfil")
        apply_preset.setObjectName("Secondary")
        apply_preset.clicked.connect(self._apply_preset)
        preset_layout.addLayout(preset_text, 1)
        preset_layout.addWidget(self.preset)
        preset_layout.addWidget(apply_preset)
        root.addWidget(presets)

        limits = QFrame()
        limits.setObjectName("Card")
        limits_layout = QVBoxLayout(limits)
        limits_layout.setContentsMargins(18, 16, 18, 16)
        limits_title = QLabel("Límites y descansos")
        limits_title.setObjectName("SectionTitle")
        limits_help = QLabel("Burnstop te avisará al llegar a estos valores. No bloquea tu ordenador.")
        limits_help.setObjectName("Subtitle")
        form = QFormLayout()
        self.continuous = self._spin(1, 480, " min")
        self.break_duration = self._spin(1, 120, " min")
        self.daily_limit = self._spin(30, 1440, " min")
        self.cooldown = self._spin(1, 1440, " min")
        self.schedule_start = QTimeEdit()
        self.schedule_end = QTimeEdit()
        self.schedule_start.setDisplayFormat("HH:mm")
        self.schedule_end.setDisplayFormat("HH:mm")
        self.alerts = QCheckBox("Mostrar notificaciones preventivas")
        self.autostart = QCheckBox("Iniciar Burnstop con Windows")
        self.excluded = QLineEdit()
        self.excluded.setPlaceholderText("ejemplo.exe, otra-app.exe")
        form.addRow("Trabajo seguido", self.continuous)
        form.addRow("Descanso mínimo", self.break_duration)
        form.addRow("Límite diario", self.daily_limit)
        form.addRow("Inicio habitual", self.schedule_start)
        form.addRow("Fin habitual", self.schedule_end)
        form.addRow("Repetir avisos cada", self.cooldown)
        limits_layout.addWidget(limits_title)
        limits_layout.addWidget(limits_help)
        limits_layout.addSpacing(6)
        limits_layout.addLayout(form)
        root.addWidget(limits)

        behavior = QFrame()
        behavior.setObjectName("Card")
        behavior_layout = QVBoxLayout(behavior)
        behavior_layout.setContentsMargins(18, 16, 18, 16)
        behavior_title = QLabel("Comportamiento")
        behavior_title.setObjectName("SectionTitle")
        behavior_help = QLabel("Las exclusiones usan el nombre del proceso, por ejemplo: obs64.exe.")
        behavior_help.setObjectName("Subtitle")
        behavior_layout.addWidget(behavior_title)
        behavior_layout.addWidget(behavior_help)
        behavior_layout.addWidget(self.alerts)
        behavior_layout.addWidget(self.autostart)
        excluded_row = QFormLayout()
        excluded_row.addRow("Aplicaciones excluidas", self.excluded)
        behavior_layout.addLayout(excluded_row)
        root.addWidget(behavior)

        apps = QFrame()
        apps.setObjectName("Card")
        apps_layout = QVBoxLayout(apps)
        apps_layout.setContentsMargins(18, 16, 18, 16)
        category_title = QLabel("Categorías de aplicaciones")
        category_title.setObjectName("SectionTitle")
        apps_layout.addWidget(category_title)
        help_label = QLabel("Las categorías ayudan a entender el historial. No cambian las alertas.")
        help_label.setObjectName("Subtitle")
        apps_layout.addWidget(help_label)
        self.apps_table = QTableWidget(0, 2)
        self.apps_table.setHorizontalHeaderLabels(["Proceso", "Categoría"])
        self.apps_table.verticalHeader().hide()
        self.apps_table.horizontalHeader().setStretchLastSection(True)
        apps_layout.addWidget(self.apps_table)
        root.addWidget(apps)

        button_row = QHBoxLayout()
        reset = QPushButton("Restaurar valores recomendados")
        reset.setObjectName("Secondary")
        reset.clicked.connect(self._restore_defaults)
        button_row.addWidget(reset)
        button_row.addStretch()
        save = QPushButton("Guardar cambios")
        save.setObjectName("Primary")
        save.clicked.connect(self._emit_save)
        button_row.addWidget(save)
        root.addLayout(button_row)
        root.addStretch()
        scroll.setWidget(content)
        outer.addWidget(scroll)

    @staticmethod
    def _spin(low: int, high: int, suffix: str) -> QSpinBox:
        spin = QSpinBox()
        spin.setRange(low, high)
        spin.setSuffix(suffix)
        return spin

    def load_settings(self, settings: AppSettings) -> None:
        self.current_settings = settings
        self.continuous.setValue(settings.continuous_work_minutes)
        self.break_duration.setValue(settings.minimum_break_minutes)
        self.daily_limit.setValue(settings.daily_limit_minutes)
        self.cooldown.setValue(settings.alert_cooldown_minutes)
        self.schedule_start.setTime(QTime.fromString(settings.usual_start, "HH:mm"))
        self.schedule_end.setTime(QTime.fromString(settings.usual_end, "HH:mm"))
        self.alerts.setChecked(settings.alerts_enabled)
        self.autostart.setChecked(settings.autostart)
        self.excluded.setText(", ".join(settings.excluded_apps))
        self._load_apps()

    def _load_apps(self) -> None:
        applications = self.database.list_applications()
        self.apps_table.setRowCount(len(applications))
        for row, (process, category) in enumerate(applications):
            process_item = QTableWidgetItem(process)
            process_item.setFlags(
                process_item.flags() & ~Qt.ItemFlag.ItemIsEditable
            )
            self.apps_table.setItem(row, 0, process_item)
            combo = QComboBox()
            combo.addItems(CATEGORIES)
            combo.setCurrentText(category if category in CATEGORIES else "Otros")
            self.apps_table.setCellWidget(row, 1, combo)
        self.apps_table.resizeColumnsToContents()

    def _emit_save(self) -> None:
        settings = AppSettings(
            continuous_work_minutes=self.continuous.value(),
            minimum_break_minutes=self.break_duration.value(),
            daily_limit_minutes=self.daily_limit.value(),
            usual_start=self.schedule_start.time().toString("HH:mm"),
            usual_end=self.schedule_end.time().toString("HH:mm"),
            alerts_enabled=self.alerts.isChecked(),
            alert_cooldown_minutes=self.cooldown.value(),
            excluded_apps=tuple(
                value.strip().lower()
                for value in self.excluded.text().split(",")
                if value.strip()
            ),
            autostart=self.autostart.isChecked(),
            tutorial_completed=self.current_settings.tutorial_completed,
        )
        for row in range(self.apps_table.rowCount()):
            process_item = self.apps_table.item(row, 0)
            category = self.apps_table.cellWidget(row, 1)
            if process_item and isinstance(category, QComboBox):
                self.database.upsert_application(process_item.text(), category.currentText())
        self.saved.emit(settings)

    def _apply_preset(self) -> None:
        profiles = {
            "balanced": (60, 5, 480, 30),
            "gentle": (45, 5, 420, 20),
            "focus": (90, 10, 540, 45),
        }
        continuous, break_minutes, daily, cooldown = profiles[str(self.preset.currentData())]
        self.continuous.setValue(continuous)
        self.break_duration.setValue(break_minutes)
        self.daily_limit.setValue(daily)
        self.cooldown.setValue(cooldown)

    def _restore_defaults(self) -> None:
        self.preset.setCurrentIndex(0)
        self._apply_preset()
        self.schedule_start.setTime(QTime(8, 0))
        self.schedule_end.setTime(QTime(18, 0))
        self.alerts.setChecked(True)
        self.excluded.clear()
