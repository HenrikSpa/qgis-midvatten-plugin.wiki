"""Home-page feature collage, composed from figures produced by the other scenes.

Runs last in the manifest: it only reads PNGs already in ctx.out_dir and paints
them into one overview image with Qt (no PIL needed), in the spirit of the old
wiki's feature_image.png -- a loose grid of screenshots with big labels.
"""
from pathlib import Path

from qgis.PyQt.QtCore import QRect, Qt
from qgis.PyQt.QtGui import QColor, QFont, QImage, QPainter, QPen

FIGURES = ["home_feature_collage"]

# (source figure, label, x, y, width) -- heights follow the source aspect ratio.
TILES = [
    ("home_tutorial_map", "Observations on the map", 20, 20, 560),
    ("plots_tsplot", "Time series plots", 600, 20, 480),
    ("plots_piper", "Piper diagrams", 1100, 20, 480),
    ("plots_section_screens", "Section plots: stratigraphy, screens, DEM, TEM", 20, 400, 640),
    ("plots_stratigraphy", "Stratigraphy plots", 680, 400, 400),
    ("edit_loggereditor_overview", "Logger data editor", 1100, 380, 480),
    ("reports_drill_report", "Drill reports", 680, 640, 400),
    ("import_logger_dialog", "Logger, CSV, Interlab4 and FieldLogger imports", 1100, 680, 480),
    ("utils_strat_symbology_map", "Stratigraphy symbology on the map", 20, 800, 640),
    ("reports_wqual_table", "Water quality tables", 680, 940, 400),
    ("getting_started_obs_points_form_screens", "Forms with a Screens tab", 1100, 980, 260),
]
CANVAS = (1600, 1260)


def compose(out_dir: Path) -> Path:
    canvas = QImage(CANVAS[0], CANVAS[1], QImage.Format.Format_RGB32)
    canvas.fill(QColor("white"))
    painter = QPainter(canvas)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    label_font = QFont("Sans", 20, QFont.Weight.Bold)
    for name, label, x, y, width in TILES:
        src = QImage(str(out_dir / f"{name}.png"))
        if src.isNull():
            raise FileNotFoundError(f"{name}.png missing in {out_dir}; run its scene first")
        height = round(src.height() * width / src.width())
        height = min(height, CANVAS[1] - y - 20)
        target = QRect(x, y, width, height)
        painter.setPen(QPen(QColor("#8a99ad"), 2))
        painter.drawImage(target, src, QRect(0, 0, src.width(), round(height * src.width() / width)))
        painter.drawRect(target)
        font = QFont(label_font)
        painter.setFont(font)
        while painter.fontMetrics().horizontalAdvance(label) + 24 > width - 20 and font.pointSize() > 11:
            font.setPointSize(font.pointSize() - 1)
            painter.setFont(font)
        metrics = painter.fontMetrics()
        text_w = metrics.horizontalAdvance(label) + 24
        box = QRect(max(x + 10, x + width - text_w - 10), y + 10, text_w, metrics.height() + 12)
        painter.fillRect(box, QColor(255, 255, 255, 235))
        painter.setPen(QPen(QColor("#1f2328")))
        painter.drawText(box, Qt.AlignmentFlag.AlignCenter, label)
    painter.setPen(QPen(QColor("#59636e")))
    painter.setFont(QFont("Sans", 11))
    painter.drawText(QRect(20, CANVAS[1] - 26, 1000, 22), Qt.AlignmentFlag.AlignLeft,
                     "Midvatten plugin 2.0.0 - fictional tutorial data")
    painter.end()
    path = out_dir / "home_feature_collage.png"
    # Downscale slightly (truecolor, no palette quantization -- avoids the
    # visible dithering an Indexed8 conversion would add to the DEM
    # tile's smooth grayscale gradient) to keep the PNG under the wiki's
    # size budget; "PNG", 0 asks Qt's writer for maximum zlib compression.
    # Keep under the wiki's 400 KB figure budget: save at full size, then
    # downscale step by step only as far as needed.
    for scale in (1.0, 0.9, 0.85, 0.8, 0.75, 0.7, 0.65):
        image = canvas if scale == 1.0 else canvas.scaled(
            round(CANVAS[0] * scale), round(CANVAS[1] * scale),
            Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation,
        )
        if not image.save(str(path), "PNG", 0):
            raise RuntimeError(f"could not save {path}")
        if path.stat().st_size <= 390_000:
            break
    return path


def scene(ctx):
    compose(ctx.out_dir)
    ctx.produced.append("home_feature_collage")
