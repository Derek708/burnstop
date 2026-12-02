"""Genera los iconos de Burnstop sin descargar recursos externos."""

from pathlib import Path
import struct

from PySide6.QtCore import QByteArray, QBuffer, QIODevice, QPointF
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPen


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

image = QImage(256, 256, QImage.Format.Format_ARGB32)
image.fill(QColor("#0c1220"))
painter = QPainter(image)
painter.setRenderHint(QPainter.RenderHint.Antialiasing)

painter.setPen(QPen(QColor("#34d399"), 22))
painter.setBrush(QColor("#12362f"))
painter.drawEllipse(35, 35, 186, 186)

path = QPainterPath(QPointF(128, 187))
path.cubicTo(QPointF(70, 155), QPointF(84, 95), QPointF(128, 65))
path.cubicTo(QPointF(172, 95), QPointF(186, 155), QPointF(128, 187))
painter.setPen(QPen(QColor("#6ee7b7"), 8))
painter.setBrush(QColor("#34d399"))
painter.drawPath(path)

painter.setPen(QPen(QColor("#0c1220"), 7))
painter.drawLine(128, 94, 128, 160)
painter.end()

png_path = ASSETS / "burnstop.png"
image.save(str(png_path), "PNG")

data = QByteArray()
buffer = QBuffer(data)
buffer.open(QIODevice.OpenModeFlag.WriteOnly)
image.save(buffer, "PNG")
png_bytes = bytes(data)

header = struct.pack("<HHH", 0, 1, 1)
entry = struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(png_bytes), 22)
(ASSETS / "burnstop.ico").write_bytes(header + entry + png_bytes)

print(f"Iconos generados en {ASSETS}")
