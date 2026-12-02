from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


FAQ = [
    ("¿Burnstop puede ver lo que escribo?", "No. No registra teclas, pantalla, documentos, mensajes ni títulos de ventanas."),
    ("¿Dónde se guardan mis datos?", "En una base de datos SQLite dentro de tu carpeta local de Windows. No se envían a internet."),
    ("¿Por qué cerrar la ventana no cierra Burnstop?", "Porque continúa cuidando tus pausas desde la bandeja del sistema, junto al reloj de Windows."),
    ("¿Cómo hago una pausa válida?", "Deja de usar teclado y ratón durante el tiempo mínimo configurado. El valor inicial es 5 minutos."),
    ("¿Qué significa Sobrecarga?", "Solo indica que superaste uno de tus límites. No es un diagnóstico médico."),
    ("¿Cómo dejo de registrar una aplicación?", "Añade el nombre de su ejecutable en Configuración → Aplicaciones excluidas."),
]


class HelpPage(QWidget):
    tutorial_requested = Signal()
    settings_requested = Signal()
    data_folder_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content = QWidget()
        root = QVBoxLayout(content)
        root.setContentsMargins(28, 24, 28, 28)
        root.setSpacing(16)

        title = QLabel("Ayuda y primeros pasos")
        title.setObjectName("Title")
        subtitle = QLabel("Respuestas sencillas para entender qué hace Burnstop y cómo configurarlo.")
        subtitle.setObjectName("Subtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        actions = QFrame()
        actions.setObjectName("AccentCard")
        actions_layout = QVBoxLayout(actions)
        actions_layout.setContentsMargins(20, 18, 20, 18)
        heading = QLabel("¿Es tu primera vez?")
        heading.setObjectName("SectionTitle")
        explanation = QLabel("El tutorial explica el resumen, los descansos y la bandeja del sistema en menos de un minuto.")
        explanation.setObjectName("Subtitle")
        explanation.setWordWrap(True)
        buttons = QHBoxLayout()
        tutorial = QPushButton("Ver tutorial")
        tutorial.setObjectName("Primary")
        tutorial.clicked.connect(self.tutorial_requested)
        settings = QPushButton("Abrir configuración")
        settings.setObjectName("Secondary")
        settings.clicked.connect(self.settings_requested)
        buttons.addWidget(tutorial)
        buttons.addWidget(settings)
        buttons.addStretch()
        actions_layout.addWidget(heading)
        actions_layout.addWidget(explanation)
        actions_layout.addLayout(buttons)
        root.addWidget(actions)

        faq_title = QLabel("Preguntas frecuentes")
        faq_title.setObjectName("SectionTitle")
        root.addWidget(faq_title)
        for question, answer in FAQ:
            card = QFrame()
            card.setObjectName("Card")
            layout = QVBoxLayout(card)
            layout.setContentsMargins(18, 14, 18, 14)
            q = QLabel(question)
            q.setStyleSheet("font-weight:700; font-size:14px")
            a = QLabel(answer)
            a.setObjectName("Subtitle")
            a.setWordWrap(True)
            layout.addWidget(q)
            layout.addWidget(a)
            root.addWidget(card)

        data = QFrame()
        data.setObjectName("Card")
        data_layout = QHBoxLayout(data)
        data_layout.setContentsMargins(18, 14, 18, 14)
        data_text = QVBoxLayout()
        data_heading = QLabel("Tus archivos locales")
        data_heading.setStyleSheet("font-weight:700")
        data_description = QLabel("Abre la carpeta donde están la base de datos y el registro de errores.")
        data_description.setObjectName("Subtitle")
        data_text.addWidget(data_heading)
        data_text.addWidget(data_description)
        open_data = QPushButton("Abrir carpeta")
        open_data.setObjectName("Secondary")
        open_data.clicked.connect(self.data_folder_requested)
        data_layout.addLayout(data_text, 1)
        data_layout.addWidget(open_data)
        root.addWidget(data)
        root.addStretch()
        scroll.setWidget(content)
        outer.addWidget(scroll)
