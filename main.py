from __future__ import annotations

import logging
import sys

from PySide6.QtCore import QLockFile, QTimer
from PySide6.QtWidgets import QApplication, QMessageBox

from database.connection import Database
from services.logging_service import configure_logging
from services.settings_service import SettingsService
from ui.main_window import MainWindow
from utils.paths import app_data_dir


def main() -> int:
    configure_logging()
    log = logging.getLogger(__name__)

    app = QApplication(sys.argv)
    app.setApplicationName("Burnstop")
    app.setOrganizationName("Burnstop")
    app.setQuitOnLastWindowClosed(False)

    lock_path = app_data_dir() / "burnstop.lock"
    lock = QLockFile(str(lock_path))
    lock.setStaleLockTime(30_000)
    if not lock.tryLock(100):
        QMessageBox.information(None, "Burnstop", "Burnstop ya se está ejecutando.")
        return 0

    try:
        database = Database(app_data_dir() / "burnstop.db")
        database.initialize()
        settings = SettingsService(database)
        window = MainWindow(database, settings)
        if "--smoke-test" in sys.argv:
            QTimer.singleShot(1_000, window.exit_application)
        elif "--background" not in sys.argv:
            window.show()
            window.show_onboarding_if_needed()
        return app.exec()
    except Exception:
        log.exception("No se pudo iniciar Burnstop")
        QMessageBox.critical(
            None,
            "Burnstop",
            "No se pudo iniciar la aplicación. Consulta burnstop.log para más detalles.",
        )
        return 1
    finally:
        lock.unlock()


if __name__ == "__main__":
    raise SystemExit(main())
