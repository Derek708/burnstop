from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QVBoxLayout, QWidget


class AboutPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)

        eyebrow = QLabel("PRIVACIDAD POR DISEÑO")
        eyebrow.setObjectName("Eyebrow")
        title = QLabel("Tus hábitos son tuyos")
        title.setObjectName("Title")
        subtitle = QLabel(
            "Burnstop necesita medir tiempo, pero no necesita saber qué escribes, lees o miras."
        )
        subtitle.setObjectName("Subtitle")
        subtitle.setWordWrap(True)
        root.addWidget(eyebrow)
        root.addWidget(title)
        root.addWidget(subtitle)

        local = QFrame()
        local.setObjectName("AccentCard")
        local_layout = QVBoxLayout(local)
        local_layout.setContentsMargins(20, 18, 20, 18)
        local_title = QLabel("Todo se queda en este ordenador")
        local_title.setObjectName("SectionTitle")
        local_text = QLabel(
            "No hay cuentas, nube, sincronización ni telemetría. La base de datos es un archivo SQLite local."
        )
        local_text.setObjectName("Subtitle")
        local_text.setWordWrap(True)
        local_layout.addWidget(local_title)
        local_layout.addWidget(local_text)
        root.addWidget(local)

        grid = QGridLayout()
        grid.setSpacing(12)
        items = [
            ("No graba pantalla", "Burnstop nunca toma capturas ni vídeo."),
            ("No registra teclas", "Solo consulta cuánto tiempo llevas sin usar teclado o ratón."),
            ("No lee contenido", "No abre documentos, mensajes, páginas web ni títulos de ventanas."),
            ("No envía datos", "La aplicación funciona sin conectarse a servidores externos."),
        ]
        for index, (heading, body) in enumerate(items):
            card = QFrame()
            card.setObjectName("Card")
            layout = QVBoxLayout(card)
            layout.setContentsMargins(18, 15, 18, 15)
            h = QLabel(heading)
            h.setStyleSheet("font-weight:700; font-size:14px")
            b = QLabel(body)
            b.setObjectName("Subtitle")
            b.setWordWrap(True)
            layout.addWidget(h)
            layout.addWidget(b)
            grid.addWidget(card, index // 2, index % 2)
        root.addLayout(grid)

        notice = QLabel(
            "Burnstop es una ayuda preventiva. No diagnostica burnout ni sustituye atención médica o psicológica."
        )
        notice.setWordWrap(True)
        notice.setStyleSheet("color:#fbbf24; padding:10px 2px")
        root.addWidget(notice)
        root.addStretch()
