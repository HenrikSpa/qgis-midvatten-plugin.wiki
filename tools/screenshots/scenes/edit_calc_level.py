"""Calculate w level from manual measurements ("Calculate levels") dialog.

CalculateLevel.show() calls self.exec() internally, so the dialog is captured
the same way as the export dialogs: a QTimer callback scheduled *before* the
action is dispatched grabs QApplication.activeModalWidget() while the modal
loop runs. ctx.open_action() cannot be used, since it looks for a new visible
top-level window after _dispatch() returns -- by then the modal is closed.

The dialog's From default is 2099-01-01, which shows nothing useful in a
figure, so the scene sets a From/To range that spans the tutorial w_levels
data (2009-10-28 .. 2012-11-28) before grabbing. The dialog is rejected right
after the screenshot, so no calculation runs and the database is untouched.
"""
from qgis.PyQt.QtCore import QDateTime, QTimer
from qgis.PyQt.QtWidgets import QApplication

FIGURE = "edit_calc_w_level_dialog"
FIGURES = [FIGURE]
FROM_DT = QDateTime.fromString("2009-01-01 00:00:00", "yyyy-MM-dd HH:mm:ss")
TO_DT = QDateTime.fromString("2012-12-31 23:59:59", "yyyy-MM-dd HH:mm:ss")


def _capture(ctx, delay_ms=900):
    def _do():
        dlg = QApplication.activeModalWidget()
        if dlg is None:
            ctx.errors[FIGURE] = "no modal dialog appeared"
            return
        dlg.from_date_time.setDateTime(FROM_DT)
        dlg.to_date_time.setDateTime(TO_DT)
        # Otherwise the date editor keeps focus and the figure shows a
        # highlighted year section.
        dlg.from_date_time.clearFocus()
        dlg.to_date_time.clearFocus()
        ctx.wait(300)
        ctx.grab(dlg, FIGURE)
        dlg.reject()

    QTimer.singleShot(delay_ms, _do)


def scene(ctx):
    ctx.select("obs_points", "obsid IN ('OW100','PW1001','Pz0917')")
    ctx.activate("obs_points")

    _capture(ctx)
    spec = next(s for s in ctx.plugin._actions_manifest if s.id == "wlvlcalculate")
    ctx.plugin._dispatch(spec)
    ctx.wait(500)

    ctx.layer("obs_points").removeSelection()
