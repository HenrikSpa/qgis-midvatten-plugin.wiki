"""Logger import dialog: format dropdown, DiverOffice file selection, and
the import progress dialog.

midvatten_utils.select_files is monkeypatched to hand back the tutorial
DiverOffice file (same pattern as import_csv.py). The progress dialog is
captured by hooking QProgressDialog.show() directly so the screenshot fires
the instant it appears, regardless of how long the (tiny) import actually
takes -- a fixed wait() proved unreliable for this one.

DiverOffice import into w_levels_logger keys on (obsid, source, date_time)
and this scene lets the import run to completion rather than cancelling it,
so afterwards the tutorial DB is rebuilt from scratch (see task-11-report.md
for the exact commands) to stay pristine for later scenes.
"""
from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtWidgets import QProgressDialog

from midvatten.tools.utils import midvatten_utils

FIGURES = [
    "import_logger_format_dropdown",
    "import_logger_dialog",
    "import_logger_progress",
]

LOGGER_PATH = "/wiki/tutorial_data/build/logger/OW100_diveroffice.MON"


def scene(ctx):
    dlg = ctx.open_action("import_logger")
    dlg.format_combo.setCurrentText("DiverOffice")
    ctx.wait(300)

    combo = dlg.format_combo
    combo.showPopup()
    ctx.wait(300)
    ctx.grab(combo.view().window(), "import_logger_format_dropdown")
    combo.hidePopup()
    ctx.wait(200)

    original_select_files = midvatten_utils.select_files
    midvatten_utils.select_files = lambda *a, **kw: [LOGGER_PATH]
    try:
        dlg.select_files_button.click()
    finally:
        midvatten_utils.select_files = original_select_files
    ctx.wait(300)
    ctx.grab(dlg, "import_logger_dialog")

    # confirm_names defaults checked, which makes _resolve_obsids always ask
    # the user for every obsid (common_utils.filter_nonexisting_values_and_ask
    # with always_ask_user=True) via a blocking dialog -- fatal headlessly.
    # OW100 is already a real obsid in the tutorial DB, so turning this off
    # lets it resolve silently via the plain existing-values match.
    dlg.confirm_names.checked = False

    original_show = QProgressDialog.show
    captured = {"done": False}

    def patched_show(self):
        original_show(self)
        if not captured["done"]:
            captured["done"] = True
            QTimer.singleShot(80, lambda: ctx.grab(self, "import_logger_progress"))

    QProgressDialog.show = patched_show
    try:
        dlg.start_import_button.click()
        ctx.wait(2000)
    finally:
        QProgressDialog.show = original_show
