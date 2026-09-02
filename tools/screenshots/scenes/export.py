"""Export dialogs: CSV export, SpatiaLite export (config + progress), and
FieldLogger export.

Both ExportData.show() (export_csv) and ExportSpatialite.show()
(export_spatialite) call dialog.exec() internally, blocking the calling
thread until the dialog is closed -- like the create-DB dialogs, so the
capture has to be scheduled with QTimer *before* triggering the action.
Unlike ctx.open_action(), which afterwards looks for a new visible
top-level window and raises if none remains (fine for tools that stay
open, wrong here since the modal is already closed by the time it
checks), these two are triggered directly via the plugin's own
dispatch so no such post-check runs.

export_spatialite additionally chains into two QProgressDialogs after
the config dialog is accepted: a non-cancelable "Creating new database"
one, then a cancelable "Exporting data" one (the only one with a Cancel
button) -- QProgressDialog.show() is hooked, as in import_logger.py, to
grab the latter as soon as it appears, then cancel it. The tutorial DB
is exported (read-only), so this is safe; the destination file at
SPATIALITE_PATH is removed afterwards.

export_fieldlogger opens a persistent (non-modal) QMainWindow via the
normal ctx.open_action() path. "Locations from: table obs_points" is
already the default whenever any tables exist, so the scene just adds a
parameter and pastes the current obs_points selection into the first
parameter group's Locations box.

The folder/file pickers in export_csv and export_spatialite are driven
through their real code paths (Browse button click) rather than by
poking private dialog state directly: QFileDialog.getExistingDirectory
and QFileDialog.getSaveFileName are monkeypatched on the modules that
import them (same technique as midvatten_utils.select_files in
import_csv.py) and restored in a finally block.
"""
from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtWidgets import QApplication, QProgressDialog

from midvatten.tools import create_db_dialogs, export_data

FIGURES = [
    "export_csv_dialog",
    "export_spatialite_dialog",
    "export_spatialite_progress",
    "export_fieldlogger_dialog",
]

CSV_EXPORT_FOLDER = "/tmp/export_csv_test"
SPATIALITE_PATH = "/tmp/export_test.sqlite"


def _trigger_action(ctx, action_id):
    """Run an action's dispatch directly, skipping open_action()'s
    new-visible-window check (wrong for actions whose tool_class(...).show()
    blocks in dialog.exec() and is long closed by the time that check runs)."""
    spec = next(s for s in ctx.plugin._actions_manifest if s.id == action_id)
    ctx.plugin._dispatch(spec)


def _cleanup_spatialite_file():
    import glob
    import os

    for path in glob.glob(SPATIALITE_PATH + "*"):
        try:
            os.remove(path)
        except OSError:
            pass


def _capture_export_csv(ctx, delay_ms=800):
    def _do():
        dlg = QApplication.activeModalWidget()
        if dlg is None:
            ctx.errors["export_csv_dialog"] = "no modal dialog appeared"
            return
        original_get_dir = export_data.QFileDialog.getExistingDirectory
        export_data.QFileDialog.getExistingDirectory = (
            lambda *a, **kw: CSV_EXPORT_FOLDER
        )
        try:
            dlg._browse_btn.click()
        finally:
            export_data.QFileDialog.getExistingDirectory = original_get_dir
        dlg._folder_edit.setCursorPosition(0)
        ctx.wait(300)
        ctx.grab(dlg, "export_csv_dialog")
        dlg.reject()

    QTimer.singleShot(delay_ms, _do)


def _capture_export_spatialite_config(ctx, delay_ms=800):
    def _do():
        dlg = QApplication.activeModalWidget()
        if dlg is None:
            ctx.errors["export_spatialite_dialog"] = "no modal dialog appeared"
            return
        original_get_save = create_db_dialogs.QFileDialog.getSaveFileName
        create_db_dialogs.QFileDialog.getSaveFileName = (
            lambda *a, **kw: (SPATIALITE_PATH, "")
        )
        try:
            dlg._browse_btn.click()
        finally:
            create_db_dialogs.QFileDialog.getSaveFileName = original_get_save
        dlg._path_edit.setCursorPosition(0)
        ctx.wait(300)
        ctx.grab(dlg, "export_spatialite_dialog")
        dlg.accept()

    QTimer.singleShot(delay_ms, _do)


def _hook_export_progress(ctx):
    """Capture the cancelable "Exporting data" QProgressDialog -- the
    non-cancelable "Creating new database" one that precedes it has a
    different label and no PyQt getter exists for its cancel button, so the
    label text is what distinguishes the two -- and cancel it right after
    the screenshot so the run doesn't wait for a full export."""
    original_show = QProgressDialog.show
    captured = {"done": False}

    def patched_show(self):
        original_show(self)
        if not captured["done"] and "Exporting" in self.labelText():
            captured["done"] = True

            def _grab():
                ctx.grab(self, "export_spatialite_progress")
                self.cancel()

            QTimer.singleShot(150, _grab)

    QProgressDialog.show = patched_show
    return original_show


def scene(ctx):
    ctx.select("obs_points", "obsid IN ('OW100','PW1001','Pz0917')")
    ctx.activate("obs_points")

    _capture_export_csv(ctx)
    _trigger_action(ctx, "export_csv")
    ctx.wait(500)

    _cleanup_spatialite_file()
    _capture_export_spatialite_config(ctx)
    original_show = _hook_export_progress(ctx)
    try:
        _trigger_action(ctx, "export_spatialite")
        ctx.wait(4000)
    finally:
        QProgressDialog.show = original_show
        _cleanup_spatialite_file()

    dlg = ctx.open_action("export_fieldlogger")
    group = dlg.parameter_groups[0]
    group.input_field_group_list = "w_levels.value;number;Water level (masl)"
    group.paste_from_selection()
    ctx.wait(300)
    ctx.grab(dlg, "export_fieldlogger_dialog")

    ctx.layer("obs_points").removeSelection()
