"""The four report tools: general drill report, custom drill report settings,
water quality table, and compact water quality report (settings + output).

How this scene drives the tools:

* All three report *generators* -- Drillreport.show() (tools/drillreport.py,
  action "drillreport"), Wqualreport.show() (tools/wqualreport.py, action
  "waterqualityreport") and CompactWqualReportUi.wqualreport() (which builds
  a Wqualreport from tools/wqualreport_compact.py) -- write an HTML report to
  a private per-call temp dir and then call
  QDesktopServices.openUrl(QUrl.fromLocalFile(reportpath)) to hand it to the
  *external* browser. There is no in-plugin viewer window for any of them:
  the only web-view dialog in the codebase (HtmlDialog, in
  tools/utils/dialog_utils.py) is used solely by the About dialog. Headless
  in Docker there is no browser to open, so openUrl() would just silently
  fail to produce anything screenshottable.

  Rather than touch the (read-only) plugin, QDesktopServices.openUrl is
  monkeypatched here to capture the QUrl it is given instead of trying to
  launch a browser, and the plugin's own HtmlDialog is then used to display
  that exact file -- the same QWebEngineView-backed viewer class the plugin
  already ships, just driven from the scene instead of an external browser.
  This is the most faithful in-QGIS rendering of "what the report looks
  like" available without a real browser.

* Drillreport and Wqualreport are plain classes (not QWidgets) whose
  tool_class(iface, ms).show() runs the whole report synchronously, so they
  are triggered directly via ctx.plugin._dispatch() (as in export.py)
  rather than ctx.open_action(), which would find no new visible window.

* DrillreportUi (custom_drillreport) and CompactWqualReportUi
  (waterqualityreportcompact) are QMainWindows with real settings widgets,
  so ctx.open_action() returns them directly and they are grabbed as-is:
  neither one is marked persistent=True in the actions manifest, but the
  QMainWindow instance stays alive as a child of iface.mainWindow() (its
  Qt parent), which is what open_action()'s new-visible-window fallback
  finds -- same pattern as the non-persistent dialogs in plots.py.

* The compact report's output is produced by clicking its own
  push_button_ok, which is passed to the same capture-and-view helper as a
  `trigger` callable instead of an action id.

Everything here only reads the tutorial database; the generated report HTML
files live in the plugin's own session temp dir (tools/utils/file_utils.
session_tempdir) and are swept by the plugin's own atexit handler, not by
this scene.
"""
from qgis.PyQt.QtGui import QDesktopServices
from qgis.PyQt.QtWidgets import QComboBox

from midvatten.tools.utils.dialog_utils import HtmlDialog

FIGURES = [
    "reports_drill_report",
    "reports_custom_drill_dialog",
    "reports_wqual_table",
    "reports_compact_wqual_dialog",
    "reports_compact_wqual_output",
]

DRILL_OBSID = "Pz0917"
# obs_points with w_qual_lab rows (see plots.py's PIPER_OBSIDS docstring for
# the general pattern of picking obsids with real lab data).
WQUAL_OBSIDS = ("Pz0917", "Pz0918", "Pz1005")


def _obsid_expression(obsids):
    return "obsid IN ({})".format(", ".join(f"'{o}'" for o in obsids))


def _trigger_action(ctx, action_id):
    spec = next(s for s in ctx.plugin._actions_manifest if s.id == action_id)
    ctx.plugin._dispatch(spec)


def _capture_and_view_report(ctx, figure, width=1050, height=750,
                              action_id=None, trigger=None, zoom=1.0):
    """Run a report generator with QDesktopServices.openUrl captured instead
    of dispatched to a (headlessly nonexistent) external browser, then show
    the resulting HTML file in the plugin's own HtmlDialog and grab it."""
    original_open_url = QDesktopServices.openUrl
    captured = {}

    def patched_open_url(url):
        captured["url"] = url
        return True

    QDesktopServices.openUrl = patched_open_url
    try:
        if trigger is not None:
            trigger()
        else:
            _trigger_action(ctx, action_id)
        ctx.wait(1000)
    finally:
        QDesktopServices.openUrl = original_open_url

    if "url" not in captured:
        raise RuntimeError(f"{figure}: report never opened a url")

    dlg = HtmlDialog(figure, captured["url"])
    dlg.setModal(False)
    dlg.resize(width, height)
    if zoom != 1.0 and hasattr(dlg.web_view, "setZoomFactor"):
        # wqualreport tables have one column per obsid+date_time reading, so
        # a full history (dozens of dates per obsid) is far wider than any
        # dialog; zooming out lets more than a couple of columns fit in the
        # figure instead of grabbing only the leftmost sliver of table 1.
        dlg.web_view.setZoomFactor(zoom)
    dlg.show()
    ctx.wait(2500)  # let the web view render the file
    ctx.grab(dlg, figure)
    dlg.close()
    ctx.wait(300)


def scene(ctx):
    ctx.select("obs_points", f"obsid = '{DRILL_OBSID}'")
    ctx.activate("obs_points")
    _capture_and_view_report(ctx, "reports_drill_report", action_id="drillreport")

    dlg = ctx.open_action("custom_drillreport")
    dlg.resize(950, 780)
    ctx.wait(500)
    ctx.grab(dlg, "reports_custom_drill_dialog")
    dlg.close()
    ctx.wait(300)

    ctx.select("obs_points", _obsid_expression(WQUAL_OBSIDS))
    ctx.activate("obs_points")
    _capture_and_view_report(ctx, "reports_wqual_table", width=1050, height=750,
                              action_id="waterqualityreport", zoom=0.65)

    # compact_w_qual_report.ui sets data_column's size-adjust policy to
    # QComboBox::AdjustToMinimumContentsLength, an enum value that existed in
    # Qt5 but was renamed/removed in Qt6 (see
    # QComboBox::SizeAdjustPolicy) -- PyQt6's generated setupUi() dies with
    # AttributeError on it the moment CompactWqualReportUi is instantiated.
    # Not something a scene can route around by not touching the widget: the
    # broken attribute lookup happens inside uic's own setupUi() before any
    # of our code runs. Worked around here (not in the read-only plugin) by
    # aliasing the missing Qt5 name to the equivalent Qt6 member for the
    # duration of the dialog's construction.
    QComboBox.AdjustToMinimumContentsLength = (
        QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
    )
    try:
        dlg = ctx.open_action("waterqualityreportcompact")
    finally:
        del QComboBox.AdjustToMinimumContentsLength
    dlg.resize(950, 780)
    ctx.wait(500)
    ctx.grab(dlg, "reports_compact_wqual_dialog")

    _capture_and_view_report(ctx, "reports_compact_wqual_output",
                              width=1050, height=750, zoom=0.65,
                              trigger=lambda: dlg.push_button_ok.click())
    dlg.close()
    ctx.wait(300)

    ctx.layer("obs_points").removeSelection()
