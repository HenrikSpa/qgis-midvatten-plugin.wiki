"""Interlab4 import dialog and the Assign obsids dialog it opens because one
tutorial lab site is deliberately unknown.

midvatten_utils.select_files is monkeypatched (see import_csv.py) to hand
back the tutorial .lab file. The scene finishes by choosing "Save draft &&
close" in the Assign obsids dialog: with nothing filled in, start_import()
then returns (obsid_assignment_dialog.DialogOutcome.SAVE_DRAFT) without
writing anything to the database, so no DB rebuild is needed.
"""
from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtWidgets import QApplication

from midvatten.tools.utils import midvatten_utils

FIGURES = ["import_interlab4_dialog", "import_interlab4_assign_obsids"]

LAB_PATH = "/wiki/tutorial_data/build/lab/interlab4_tutorial.lab"


def _capture_assign_obsids(ctx, delay_ms=1200):
    def _do():
        new = [
            w
            for w in QApplication.topLevelWidgets()
            if w.isVisible() and w.windowTitle().lower().startswith("assign obsid")
        ]
        if not new:
            titles = [w.windowTitle() for w in QApplication.topLevelWidgets() if w.isVisible()]
            ctx.errors["import_interlab4_assign_obsids"] = (
                f"Assign obsids dialog not found; visible titles: {titles}"
            )
            return
        assign = new[0]
        ctx.grab(assign, "import_interlab4_assign_obsids")
        assign.save_draft_button.click()

    QTimer.singleShot(delay_ms, _do)


def scene(ctx):
    dlg = ctx.open_action("import_interlab4")

    # tools/tutorial_data/build.py seeds w_qual_lab directly from the same
    # rows this .lab file is generated from, so with the default "Skip
    # imported reports" checked, get_imported_reports() would filter every
    # row out and the table would render empty. Uncheck it so the demo
    # import shows real rows (and still opens Assign obsids, since one site
    # is deliberately absent from obs_points).
    dlg.skip_imported_reports.setChecked(False)

    original_select_files = midvatten_utils.select_files
    midvatten_utils.select_files = lambda *a, **kw: [LAB_PATH]
    try:
        dlg.select_files_button.click()
    finally:
        midvatten_utils.select_files = original_select_files
    ctx.wait(500)
    ctx.grab(dlg, "import_interlab4_dialog")

    # get_selected_lablitteras() reads QTableWidgetItem.isSelected(), but the
    # items are built with flags=Qt.ItemIsSelectable only (no ItemIsEnabled),
    # and empirically neither table.selectAll() nor per-row
    # selectRow()/setSelected(True) manage to mark them selected under Qt6 in
    # this headless setup. Call start_import() directly with every parsed
    # lablittera instead of driving row selection through the table widget.
    _capture_assign_obsids(ctx)
    dlg.start_import(
        dlg.all_lab_results,
        list(dlg.all_lab_results.keys()),
        dlg.ignore_provtagningsorsak.isChecked(),
    )
    ctx.wait(2000)
