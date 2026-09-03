"""Home-page feature collage, composed from figures produced by the other scenes.

Runs last in the manifest: it only reads PNGs already in ctx.out_dir and paints
them into one overview image with Qt (no PIL needed), in the spirit of the old
wiki's feature_image.png -- a grid of screenshots with big labels.

Every tile shows its whole source figure, scaled down only mildly (never
below about 0.6) with a smooth filter on a large canvas, and the composed image
is never downscaled again -- that keeps text readable. The file is therefore
larger than the ~400 KB budget the other figures keep to; this hero image is
the one deliberate exception.
"""
from pathlib import Path

from qgis.PyQt.QtCore import QRect, Qt
from qgis.PyQt.QtGui import QColor, QFont, QImage, QPainter, QPen

FIGURES = ["home_feature_collage"]

# Rows of (source figure, label, tile width); heights follow the source aspect
# ratio, rows are stacked with a gutter, and the canvas grows to fit.
ROWS = [
    [("home_tutorial_map", "Observations on the map", 780),
     ("plots_tsplot", "Time series plots", 780),
     ("plots_piper", "Piper diagrams", 620)],
    [("plots_section_screens", "Section plots: stratigraphy, screens, DEM, TEM", 780),
     ("plots_stratigraphy", "Stratigraphy plots", 700),
     ("edit_loggereditor_overview", "Logger data editor", 780)],
    [("utils_strat_symbology_map", "Stratigraphy symbology on the map", 780),
     ("reports_drill_report", "Drill reports", 700),
     ("reports_wqual_table", "Water quality tables", 700)],
    [("getting_started_obs_points_form", "Observation point form", 489),
     ("import_logger_dialog", "Logger, CSV, Interlab4 and FieldLogger imports", 900),
     ("plots_custom_dialog", "Custom plots", 780)],
]
GUTTER = 20
CANVAS_WIDTH = 2400


def _load(out_dir: Path, name: str) -> QImage:
    src = QImage(str(out_dir / f"{name}.png"))
    if src.isNull():
        raise FileNotFoundError(f"{name}.png missing in {out_dir}; run its scene first")
    return src


def compose(out_dir: Path) -> Path:
    # Pass 1: sizes.
    laid_out = []
    y = GUTTER
    for row in ROWS:
        x = GUTTER
        tiles = []
        row_h = 0
        for name, label, width in row:
            src = _load(out_dir, name)
            width = min(width, src.width())  # never upscale
            height = round(src.height() * width / src.width())
            tiles.append((src, label, x, y, width, height))
            x += width + GUTTER
            row_h = max(row_h, height)
        laid_out.append(tiles)
        y += row_h + GUTTER
    canvas_h = y + 30
    canvas = QImage(CANVAS_WIDTH, canvas_h, QImage.Format.Format_RGB32)
    canvas.fill(QColor("white"))
    painter = QPainter(canvas)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    label_font = QFont("Sans", 22, QFont.Weight.Bold)
    for tiles in laid_out:
        for src, label, x, y, width, height in tiles:
            scaled = src if width == src.width() else src.scaled(
                width, height, Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            painter.drawImage(x, y, scaled)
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
    painter.drawText(QRect(GUTTER, canvas_h - 26, 1000, 22), Qt.AlignmentFlag.AlignLeft,
                     "Midvatten plugin 2.0.0 - fictional tutorial data")
    painter.end()
    path = out_dir / "home_feature_collage.png"
    if not canvas.save(str(path), "PNG", 0):
        raise RuntimeError(f"could not save {path}")
    return path


def scene(ctx):
    compose(ctx.out_dir)
    ctx.produced.append("home_feature_collage")
