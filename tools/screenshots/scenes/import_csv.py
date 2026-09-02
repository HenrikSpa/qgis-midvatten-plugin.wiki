"""CSV import dialog, its modal file-load sub-dialog, and the "Logger series
metadata" block that appears when the destination table is w_levels_logger.

midvatten_utils.select_files (the native file picker) is monkeypatched here
-- like settings.py patches addDockWidget -- to hand back the tutorial CSV
without a real file dialog; the sub-dialog's own _browse() then runs its
normal code path (encoding preview included) against that path. The
destination table is picked programmatically and no import is ever started,
so the tutorial DB is untouched.
"""
from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtWidgets import QApplication

from midvatten.tools.utils import midvatten_utils

FIGURES = [
    "import_csv_load_file",
    "import_csv_dialog",
    "import_csv_logger_series_block",
]

CSV_PATH = "/wiki/tutorial_data/build/csv/w_levels.csv"


def _capture_and_load(ctx, delay_ms=800):
    """Schedule a grab of the modal CsvFileLoadDialog, then drive it to pick
    CSV_PATH (via the monkeypatched select_files) and accept."""

    def _do():
        load_dlg = QApplication.activeModalWidget()
        if load_dlg is None:
            ctx.errors["import_csv_load_file"] = "no modal dialog appeared"
            return
        load_dlg._browse()
        ctx.wait(300)
        ctx.grab(load_dlg, "import_csv_load_file")
        load_dlg.accept()

    QTimer.singleShot(delay_ms, _do)


def scene(ctx):
    original_select_files = midvatten_utils.select_files
    midvatten_utils.select_files = lambda *a, **kw: [CSV_PATH]
    try:
        dlg = ctx.open_action("import_csv")
        _capture_and_load(ctx)
        dlg.select_file_button.click()
        ctx.wait(1500)
    finally:
        midvatten_utils.select_files = original_select_files

    dlg.table_chooser.import_method = "w_levels"
    ctx.wait(300)
    ctx.grab(dlg, "import_csv_dialog")

    dlg.table_chooser.import_method = "w_levels_logger"
    ctx.wait(300)
    ctx.grab(dlg, "import_csv_logger_series_block")
