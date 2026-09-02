"""Calculate average flow ("Calculate Aveflow from Accvol") dialog.

Same capture pattern as edit_calc_level.py: CalculateAveflow.show() calls
self.exec(), so the grab is scheduled with a QTimer before the action is
dispatched. The action requires a selection; PW1001 is the tutorial obsid
with 'Accvol' rows in w_flow (2010-12-09 .. 2012-11-28), so the scene selects
it and sets a From/To range that spans those rows instead of the dialog's
2099-01-01 default. The dialog is rejected right after the screenshot, so
nothing is calculated or written.
"""
from qgis.PyQt.QtCore import QDateTime, QTimer
from qgis.PyQt.QtWidgets import QApplication

FIGURE = "edit_calc_aveflow_dialog"
FIGURES = [FIGURE]
FROM_DT = QDateTime.fromString("2010-01-01 00:00:00", "yyyy-MM-dd HH:mm:ss")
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
    ctx.select("obs_points", "obsid = 'PW1001'")
    ctx.activate("obs_points")

    _capture(ctx)
    spec = next(s for s in ctx.plugin._actions_manifest if s.id == "calculate_aveflow")
    ctx.plugin._dispatch(spec)
    ctx.wait(500)

    ctx.layer("obs_points").removeSelection()
