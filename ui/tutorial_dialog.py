from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)


PAGES = [
    (
        "Bienvenido a Burnstop",
        "Tu recordatorio privado para trabajar con pausas más saludables.",
        "Burnstop observa cuánto tiempo usas cada aplicación, pero nunca mira lo que haces dentro de ella. "
        "Todo se procesa y se guarda únicamente en tu ordenador.",
        "01",
    ),
    (
        "Entiende el resumen",
        "Tres colores, una lectura rápida.",
        "Estable significa que sigues dentro de tus límites. Atención indica que te acercas a ellos. "
        "Sobrecarga significa que has superado un límite configurado y conviene descansar.",
        "02",
    ),
    (
        "¿Qué cuenta como descanso?",
        "Alejarse del teclado y del ratón durante el tiempo que tú elijas.",
        "Por defecto, Burnstop considera descanso una inactividad de 5 minutos. Puedes cambiarlo, igual que "
        "el límite de trabajo continuo, la jornada diaria y tu horario habitual.",
        "03",
    ),
    (
        "Burnstop sigue en segundo plano",
        "Cerrar la ventana no detiene la aplicación.",
        "Encontrarás Burnstop junto al reloj de Windows. Desde ese icono puedes abrirlo, pausar el seguimiento "
        "o salir completamente. También puedes activar el inicio automático.",
        "04",
    ),
]


class TutorialDialog(QDialog):
    completed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Primeros pasos con Burnstop")
        self.setModal(True)
        self.setMinimumSize(680, 470)
        self.resize(720, 500)

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 26, 28, 24)
        root.setSpacing(18)
        eyebrow = QLabel("TUTORIAL RÁPIDO · MENOS DE 1 MINUTO")
        eyebrow.setObjectName("Eyebrow")
        root.addWidget(eyebrow)

        self.stack = QStackedWidget()
        for title, subtitle, body, number in PAGES:
            self.stack.addWidget(self._page(title, subtitle, body, number))
        root.addWidget(self.stack, 1)

        footer = QHBoxLayout()
        self.progress = QLabel()
        self.progress.setObjectName("Subtitle")
        self.skip = QPushButton("Omitir")
        self.skip.setObjectName("Secondary")
        self.skip.clicked.connect(self._finish)
        self.back = QPushButton("Anterior")
        self.back.setObjectName("Secondary")
        self.back.clicked.connect(self._previous)
        self.next = QPushButton("Siguiente")
        self.next.setObjectName("Primary")
        self.next.clicked.connect(self._next)
        footer.addWidget(self.progress)
        footer.addStretch()
        footer.addWidget(self.skip)
        footer.addWidget(self.back)
        footer.addWidget(self.next)
        root.addLayout(footer)
        self._sync_controls()

    @staticmethod
    def _page(title: str, subtitle: str, body: str, number: str) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 10, 0, 10)
        layout.setSpacing(16)
        badge = QLabel(number)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setFixedSize(58, 58)
        badge.setStyleSheet(
            "background:#173c36; color:#6ee7b7; border-radius:29px; font-size:20px; font-weight:800"
        )
        heading = QLabel(title)
        heading.setObjectName("Title")
        detail = QLabel(subtitle)
        detail.setStyleSheet("font-size:17px; color:#cbd5e1; font-weight:600")
        detail.setWordWrap(True)
        copy = QLabel(body)
        copy.setObjectName("Subtitle")
        copy.setWordWrap(True)
        copy.setStyleSheet("font-size:14px; color:#9cabc0; line-height:1.45")
        card = QFrame()
        card.setObjectName("AccentCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 18, 20, 18)
        card_layout.addWidget(copy)
        layout.addWidget(badge)
        layout.addWidget(heading)
        layout.addWidget(detail)
        layout.addWidget(card)
        layout.addStretch()
        return page

    def _previous(self) -> None:
        self.stack.setCurrentIndex(max(0, self.stack.currentIndex() - 1))
        self._sync_controls()

    def _next(self) -> None:
        if self.stack.currentIndex() == self.stack.count() - 1:
            self._finish()
            return
        self.stack.setCurrentIndex(self.stack.currentIndex() + 1)
        self._sync_controls()

    def _finish(self) -> None:
        self.completed.emit()
        self.accept()

    def _sync_controls(self) -> None:
        index = self.stack.currentIndex()
        self.progress.setText(f"Paso {index + 1} de {self.stack.count()}")
        self.back.setEnabled(index > 0)
        self.next.setText("Empezar" if index == self.stack.count() - 1 else "Siguiente")
