"""Home-page feature collage, composed from figures produced by the other scenes.

Runs last in the manifest: it only reads PNGs already in ctx.out_dir and paints
them into one overview image with Qt (no PIL needed), in the spirit of the old
wiki's feature_image.png -- a grid of screenshots with big labels.

Every tile is a 1:1 crop of its source figure (no scaling), so text stays as
sharp as in the source. That makes the file larger than the ~400 KB budget the
other figures keep to; this hero image is the one deliberate exception.
"""
from pathlib import Path

from qgis.PyQt.QtCore import QRect, Qt
from qgis.PyQt.QtGui import QColor, QFont, QImage, QPainter, QPen

FIGURES = ["home_feature_collage"]

# (source figure, label, x, y, width, height, crop origin) -- the crop origin is
# the top-left corner of the region copied 1:1 from the source; None centres it.
TILES = [
    ("home_tutorial_map", "Observations on the map", 20, 20, 660, 420, (320, 200)),
    ("plots_tsplot", "Time series plots", 700, 20, 660, 420, (0, 60)),
    ("plots_piper", "Piper diagrams", 1380, 20, 660, 420, (170, 150)),
    ("plots_section_screens", "Section plots: stratigraphy, screens, DEM, TEM", 20, 460, 800, 440, (40, 60)),
    ("plots_stratigraphy", "Stratigraphy plots", 840, 460, 560, 440, (0, 0)),
    ("edit_loggereditor_overview", "Logger data editor", 1420, 460, 620, 440, (0, 50)),
    ("utils_strat_symbology_map", "Stratigraphy symbology on the map", 20, 920, 640, 480, (100, 230)),
    ("reports_drill_report", "Drill reports", 680, 920, 440, 480, (0, 0)),
    ("reports_wqual_table", "Water quality tables", 1140, 920, 440, 480, (0, 0)),
    ("getting_started_obs_points_form", "Observation point form", 1600, 920, 440, 480, (0, 0)),
]
CANVAS = (2060, 1420)


def _crop_rect(src: QImage, width: int, height: int, origin) -> QRect:
    w = min(width, src.width())
    h = min(height, src.height())
    if origin is None:
        x = (src.width() - w) // 2
        y = (src.height() - h) // 2
    else:
        x = min(max(origin[0], 0), src.width() - w)
        y = min(max(origin[1], 0), src.height() - h)
    return QRect(x, y, w, h)


def compose(out_dir: Path) -> Path:
    canvas = QImage(CANVAS[0], CANVAS[1], QImage.Format.Format_RGB32)
    canvas.fill(QColor("white"))
    painter = QPainter(canvas)
    label_font = QFont("Sans", 22, QFont.Weight.Bold)
    for name, label, x, y, width, height, origin in TILES:
        src = QImage(str(out_dir / f"{name}.png"))
        if src.isNull():
            raise FileNotFoundError(f"{name}.png missing in {out_dir}; run its scene first")
        crop = _crop_rect(src, width, height, origin)
        # 1:1 copy, centred inside the tile if the source is smaller than it.
        tx = x + (width - crop.width()) // 2
        ty = y + (height - crop.height()) // 2
        painter.drawImage(tx, ty, src, crop.x(), crop.y(), crop.width(), crop.height())
        painter.setPen(QPen(QColor("#8a99ad"), 2))
        painter.drawRect(QRect(x, y, width, height))
        font = QFont(label_font)
        painter.setFont(font)
        while painter.fontMetrics().horizontalAdvance(label) + 28 > width - 20 and font.pointSize() > 12:
            font.setPointSize(font.pointSize() - 1)
            painter.setFont(font)
        metrics = painter.fontMetrics()
        text_w = metrics.horizontalAdvance(label) + 28
        box = QRect(max(x + 10, x + width - text_w - 10), y + 10, text_w, metrics.height() + 14)
        painter.fillRect(box, QColor(255, 255, 255, 235))
        painter.setPen(QPen(QColor("#1f2328")))
        painter.drawText(box, Qt.AlignmentFlag.AlignCenter, label)
    painter.setPen(QPen(QColor("#59636e")))
    painter.setFont(QFont("Sans", 12))
    painter.drawText(QRect(20, CANVAS[1] - 26, 1000, 22), Qt.AlignmentFlag.AlignLeft,
                     "Midvatten plugin 2.0.0 - fictional tutorial data")
    painter.end()
    path = out_dir / "home_feature_collage.png"
    if not canvas.save(str(path), "PNG", 0):
        raise RuntimeError(f"could not save {path}")
    return path


def scene(ctx):
    compose(ctx.out_dir)
    ctx.produced.append("home_feature_collage")
