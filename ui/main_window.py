from __future__ import annotations

import logging
import csv
import json
from datetime import datetime, timedelta

from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtGui import QAction, QColor, QCloseEvent, QDesktopServices, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from core.rules import RuleEngine
from database.connection import Database
from services.activity_service import ActivityService
from services.autostart_service import set_autostart
from services.settings_service import AppSettings, SettingsService
from ui.about_page import AboutPage
from ui.dashboard_page import DashboardPage
from ui.history_page import HistoryPage
from ui.help_page import HelpPage
from ui.settings_page import SettingsPage
from ui.styles import APP_STYLE
from ui.tutorial_dialog import TutorialDialog
from utils.paths import app_data_dir


class MainWindow(QMainWindow):
    def __init__(self, database: Database, settings_service: SettingsService):
        super().__init__()
        self.database = database
        self.settings_service = settings_service
        self.settings = settings_service.load()
        self.rule_engine = RuleEngine()
        self.activity = ActivityService(database, settings_service)
        self.activity.metrics_changed.connect(self._schedule_refresh)
        self.activity.error.connect(self._tracking_error)
        self._exiting = False
        self._paused = False
        self._refresh_pending = False
        self._tutorial: TutorialDialog | None = None

        self.setWindowTitle("Burnstop")
        self.setMinimumSize(980, 680)
        self.resize(1120, 760)
        self.setStyleSheet(APP_STYLE)
        self.icon = self._make_icon()
        self.setWindowIcon(self.icon)
        self._build_ui()
        self._build_tray()
        self.settings_page.load_settings(self.settings)
        self.refresh_dashboard()
        self.refresh_history(7)
        self.activity.start()

        self.refresh_timer = QTimer(self)
        self.refresh_timer.setInterval(30_000)
        self.refresh_timer.timeout.connect(self.refresh_dashboard)
        self.refresh_timer.start()

    def _build_ui(self) -> None:
        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(210)
        nav = QVBoxLayout(sidebar)
        nav.setContentsMargins(14, 18, 14, 18)
        brand = QLabel("●  BURNSTOP")
        brand.setObjectName("Brand")
        nav.addWidget(brand)
        tagline = QLabel("Pausas más conscientes")
        tagline.setObjectName("Subtitle")
        tagline.setContentsMargins(8, 0, 0, 0)
        nav.addWidget(tagline)
        nav.addSpacing(18)

        self.stack = QStackedWidget()
        self.dashboard_page = DashboardPage()
        self.history_page = HistoryPage()
        self.settings_page = SettingsPage(self.database)
        self.help_page = HelpPage()
        self.about_page = AboutPage()
        for page in [
            self.dashboard_page,
            self.history_page,
            self.settings_page,
            self.help_page,
            self.about_page,
        ]:
            self.stack.addWidget(page)

        labels = ["Inicio", "Historial", "Configuración", "Ayuda", "Privacidad"]
        self.nav_buttons: list[QPushButton] = []
        for index, text in enumerate(labels):
            button = QPushButton(text)
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: self._navigate(i))
            nav.addWidget(button)
            self.nav_buttons.append(button)
        self.nav_buttons[0].setChecked(True)
        nav.addStretch()
        self.tracking_status = QLabel("●  Seguimiento activo")
        self.tracking_status.setStyleSheet("color:#6ee7b7; padding:8px; font-weight:600")
        nav.addWidget(self.tracking_status)
        self.pause_button = QPushButton("Pausar seguimiento")
        self.pause_button.setObjectName("Secondary")
        self.pause_button.clicked.connect(self.toggle_pause)
        nav.addWidget(self.pause_button)

        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(central)
        self.history_page.range_changed.connect(self.refresh_history)
        self.history_page.export_requested.connect(self.export_history)
        self.settings_page.saved.connect(self.save_settings)
        self.help_page.tutorial_requested.connect(self.show_tutorial)
        self.help_page.settings_requested.connect(lambda: self._navigate(2))
        self.help_page.data_folder_requested.connect(self.open_data_folder)

    def _build_tray(self) -> None:
        self.tray = QSystemTrayIcon(self.icon, self)
        self.tray.setToolTip("Burnstop · seguimiento activo")
        menu = QMenu()
        open_action = QAction("Abrir Burnstop", self)
        open_action.triggered.connect(self.show_from_tray)
        self.pause_action = QAction("Pausar seguimiento", self)
        self.pause_action.triggered.connect(self.toggle_pause)
        exit_action = QAction("Salir completamente", self)
        exit_action.triggered.connect(self.exit_application)
        menu.addAction(open_action)
        menu.addAction(self.pause_action)
        menu.addSeparator()
        menu.addAction(exit_action)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(
            lambda reason: self.show_from_tray()
            if reason == QSystemTrayIcon.ActivationReason.Trigger
            else None
        )
        self.tray.show()

    @staticmethod
    def _make_icon() -> QIcon:
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor("#10b981"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(4, 4, 56, 56)
        painter.setBrush(QColor("#0f172a"))
        painter.drawEllipse(19, 19, 26, 26)
        painter.end()
        return QIcon(pixmap)

    def _navigate(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)
        if index == 1:
            self.refresh_history(int(self.history_page.range.currentData()))
        elif index == 2:
            self.settings_page.load_settings(self.settings)

    def _schedule_refresh(self) -> None:
        if not self._refresh_pending:
            self._refresh_pending = True
            QTimer.singleShot(500, self.refresh_dashboard)

    def refresh_dashboard(self) -> None:
        self._refresh_pending = False
        self.settings = self.settings_service.load()
        metrics = self.database.dashboard_metrics(
            minimum_break_minutes=self.settings.minimum_break_minutes
        )
        level = self.rule_engine.risk_level(metrics, self.settings)
        self.dashboard_page.update_metrics(metrics, self.settings, level)
        self._show_due_alerts(metrics)

    def refresh_history(self, days: int) -> None:
        self.history_page.set_history(
            self.database.history(days, self.settings.minimum_break_minutes)
        )

    def _show_due_alerts(self, metrics) -> None:
        now = datetime.now()
        cooldown = timedelta(minutes=self.settings.alert_cooldown_minutes)
        for alert in self.rule_engine.evaluate(metrics, self.settings, now):
            last = self.database.last_alert_at(alert.kind)
            if last is not None and now - last < cooldown:
                continue
            self.tray.showMessage(
                alert.title, alert.message, QSystemTrayIcon.MessageIcon.Information, 8_000
            )
            self.database.record_alert(alert.kind, alert.message)

    def save_settings(self, settings: AppSettings) -> None:
        try:
            self.settings_service.save(settings)
            set_autostart(settings.autostart)
            self.settings = settings
            self.refresh_dashboard()
            QMessageBox.information(self, "Burnstop", "Configuración guardada.")
        except Exception:
            logging.getLogger(__name__).exception("No se pudo guardar la configuración")
            QMessageBox.warning(self, "Burnstop", "No se pudo guardar la configuración.")

    def toggle_pause(self) -> None:
        self._paused = not self._paused
        self.activity.pause(self._paused)
        label = "Reanudar seguimiento" if self._paused else "Pausar seguimiento"
        self.pause_button.setText(label)
        self.pause_action.setText(label)
        self.tray.setToolTip(
            "Burnstop · seguimiento pausado" if self._paused else "Burnstop · seguimiento activo"
        )
        self.tracking_status.setText(
            "●  Seguimiento pausado" if self._paused else "●  Seguimiento activo"
        )
        self.tracking_status.setStyleSheet(
            ("color:#fbbf24;" if self._paused else "color:#6ee7b7;")
            + " padding:8px; font-weight:600"
        )

    def show_tutorial(self) -> None:
        if self._tutorial is not None and self._tutorial.isVisible():
            self._tutorial.raise_()
            return
        self._tutorial = TutorialDialog(self)
        self._tutorial.completed.connect(self._complete_tutorial)
        self._tutorial.show()

    def show_onboarding_if_needed(self) -> None:
        if not self.settings.tutorial_completed:
            QTimer.singleShot(350, self.show_tutorial)

    def _complete_tutorial(self) -> None:
        self.settings_service.mark_tutorial_completed()
        self.settings = self.settings_service.load()

    def open_data_folder(self) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(app_data_dir())))

    def export_history(self, days: int) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar historial",
            f"burnstop-historial-{days}-dias.csv",
            "Archivo CSV (*.csv)",
        )
        if not path:
            return
        try:
            summaries = self.database.history(days, self.settings.minimum_break_minutes)
            with open(path, "w", newline="", encoding="utf-8-sig") as handle:
                writer = csv.writer(handle)
                writer.writerow(
                    ["Fecha", "Tiempo activo (min)", "Tiempo inactivo (min)", "Descansos", "Sesión más larga (min)", "Cambios de app", "Aplicaciones principales"]
                )
                for item in summaries:
                    apps = ", ".join(name for name, _ in json.loads(item.top_apps)[:3])
                    writer.writerow(
                        [item.day.isoformat(), round(item.active_seconds / 60, 1), round(item.idle_seconds / 60, 1), item.break_count, round(item.longest_session_seconds / 60, 1), item.app_switches, apps]
                    )
            QMessageBox.information(self, "Historial exportado", "El archivo CSV se guardó correctamente.")
        except Exception:
            logging.getLogger(__name__).exception("No se pudo exportar el historial")
            QMessageBox.warning(self, "Burnstop", "No se pudo exportar el historial.")

    def show_from_tray(self) -> None:
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, event: QCloseEvent) -> None:
        if self._exiting or not QSystemTrayIcon.isSystemTrayAvailable():
            self._exiting = True
            self._shutdown()
            event.accept()
            QApplication.quit()
            return
        event.ignore()
        self.hide()
        self.tray.showMessage(
            "Burnstop sigue activo",
            "El seguimiento continúa en segundo plano. Puedes pausarlo desde la bandeja.",
            QSystemTrayIcon.MessageIcon.Information,
            4_000,
        )

    def exit_application(self) -> None:
        self._exiting = True
        self._shutdown()
        self.tray.hide()
        QApplication.quit()

    def _shutdown(self) -> None:
        if self.activity.thread.isRunning():
            self.activity.stop()

    def _tracking_error(self, message: str) -> None:
        self.tray.showMessage(
            "Seguimiento detenido",
            "Se produjo un error local. Consulta el archivo de registro.",
            QSystemTrayIcon.MessageIcon.Warning,
            8_000,
        )
