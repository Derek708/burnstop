from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout


class MetricCard(QFrame):
    def __init__(self, label: str, value: str = "—", help_text: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        caption = QLabel(label)
        caption.setObjectName("MetricLabel")
        if help_text:
            caption.setToolTip(help_text)
            self.setToolTip(help_text)
        self.value = QLabel(value)
        self.value.setObjectName("Metric")
        layout.addWidget(caption)
        layout.addWidget(self.value)


def section_title(title: str, description: str = "") -> tuple[QLabel, QLabel]:
    heading = QLabel(title)
    heading.setObjectName("SectionTitle")
    detail = QLabel(description)
    detail.setObjectName("Subtitle")
    detail.setWordWrap(True)
    return heading, detail


def duration(seconds: float) -> str:
    total_minutes = max(0, int(seconds // 60))
    hours, minutes = divmod(total_minutes, 60)
    return f"{hours} h {minutes:02d} min" if hours else f"{minutes} min"
