"""The logger editor ("Edit water level logger data", action wlvlloggcalibrate).

Six figures from one persistent QMainWindow: the whole window (overview,
duplicate banner, reference series dock) plus close-ups of the left-hand tab
widget (Adjust level, Series) and the free-standing Resolve duplicate
timestamps dialog.

Notes on how this scene drives the tool:

* The editor's designer geometry is 1260x943, which does not fit the
  1600x1000 Xvfb screen once window decorations are added, so it is resized
  to 1500x900 before anything is grabbed.
* Picking an obsid in combobox_obsid is what triggers a plot; the label
  carries an " (uncalibrated)" suffix for loggers whose level_masl is NULL
  (which is the case for both tutorial loggers), so the index is looked up by
  the bare obsid prefix.
* From/To default to 2099-12-31. Every figure needs a real range (the Series
  tab summary and the Resolve dialog are both range-driven), so the range is
  reset to the OW100 data extent after every reload.
* load_obsid_and_init() re-reads the database only when the obsid changes, so
  after the duplicate rows are inserted behind the editor's back the buffer is
  refreshed the way a user would: switch the combobox to the other obsid and
  back. Nothing private is poked to force it.
* Buttons that only exist as local variables or private attributes inside the
  plugin (the dock's "+ Add", the banner's "Resolve duplicates…") are found by
  their label text rather than by attribute access. The one exception is the
  reference series dialog's filter row: its class is module-private, but it is
  imported to locate the row with findChildren() and then driven through its
  own set_col()/set_selected_values() API.

Duplicate timestamps: w_levels_logger has PRIMARY KEY (obsid, date_time) *and*
a UNIQUE INDEX on (obsid, datetime(date_time)), so the duplicate row the brief
describes cannot simply be inserted -- both constraints reject it. The scene
therefore drops the unique index, inserts six rows that repeat six existing
instants with the seconds cut off the timestamp text (three with identical
values -> "redundant", three with head_cm + 5 -> "conflict", which is what
makes the Resolve dialog show two buckets), and in a finally block deletes
them again (they are the only rows whose date_time text is not 19 characters
long) and recreates the index. The row count is asserted back at 27501.
"""
import sqlite3

from qgis.PyQt.QtCore import QDateTime, QTimer
from qgis.PyQt.QtWidgets import QApplication, QListWidget, QPushButton

from midvatten.tools.loggereditor_refseries import _FilterRow

FIGURES = [
    "edit_loggereditor_overview",
    "edit_loggereditor_adjust_level",
    "edit_loggereditor_series_tab",
    "edit_loggereditor_duplicates",
    "edit_loggereditor_resolve_duplicates",
    "edit_loggereditor_reference_series",
]

FIG_DUPES = "edit_loggereditor_duplicates"
FIG_RESOLVE = "edit_loggereditor_resolve_duplicates"
FIG_REF = "edit_loggereditor_reference_series"

DB = "/wiki/tutorial_data/build/tutorial.sqlite"
OBSID = "OW100"
OTHER_OBSID = "PW1001"
DATA_FROM = "2010-12-10 10:10:00"
DATA_TO = "2012-06-26 10:00:00"
LOGGER_ELEVATION = "38.87000"
EXPECTED_ROWS = 27501

UNIQUE_INDEX = "uq_w_levels_logger_obsid_dt"
CREATE_UNIQUE_INDEX = (
    f"CREATE UNIQUE INDEX IF NOT EXISTS {UNIQUE_INDEX}"
    " ON w_levels_logger (obsid, datetime(date_time))"
)
INSERT_DUPES = """
INSERT INTO w_levels_logger (obsid, date_time, head_cm, temp_degc, series_id)
SELECT obsid, substr(date_time, 1, 16), head_cm + ?, temp_degc, series_id
FROM (SELECT obsid, date_time, head_cm, temp_degc, series_id
      FROM w_levels_logger WHERE obsid = ? AND length(date_time) = 19
      ORDER BY date_time LIMIT 3 OFFSET ?)
"""

# The tutorial database ships w_levels.level_masl empty on purpose: filling it
# from obs_points.h_toc is what the Calculate levels tool (the first figure on
# the Edit data page) does. The logger editor plots w_levels.level_masl as the
# manual measurement series and normalizes the logger head line against it, so
# without this step every logger figure would show a bare, unreferenced head
# line. The scene therefore performs exactly that calculation for OW100 up
# front and undoes it afterwards, leaving the shipped database untouched.
CALC_W_LEVELS = """
UPDATE w_levels
   SET h_toc = (SELECT h_toc FROM obs_points o WHERE o.obsid = w_levels.obsid),
       level_masl = (SELECT h_toc FROM obs_points o WHERE o.obsid = w_levels.obsid)
                    - meas
 WHERE obsid = ? AND meas IS NOT NULL
"""
REVERT_W_LEVELS = "UPDATE w_levels SET h_toc = NULL, level_masl = NULL WHERE obsid = ?"


# --- small widget helpers ---------------------------------------------


def _button(widget, text_prefix):
    """The first QPushButton under `widget` whose label starts with prefix."""
    for button in widget.findChildren(QPushButton):
        if button.text().startswith(text_prefix):
            return button
    labels = sorted({b.text() for b in widget.findChildren(QPushButton) if b.text()})
    raise LookupError(f"no button starting with {text_prefix!r}; available: {labels}")


def _set_combo(combo, text):
    idx = combo.findText(text)
    if idx < 0:
        items = [combo.itemText(i) for i in range(combo.count())]
        raise LookupError(f"no combo entry {text!r}; available: {items}")
    combo.setCurrentIndex(idx)


def _obsid_index(combo, obsid):
    for i in range(combo.count()):
        if combo.itemText(i).split(" ")[0] == obsid:
            return i
    items = [combo.itemText(i) for i in range(combo.count())]
    raise LookupError(f"obsid {obsid!r} not in combobox; available: {items}")


def _set_range(tool):
    fmt = "yyyy-MM-dd HH:mm:ss"
    tool.from_date_time.setDateTime(QDateTime.fromString(DATA_FROM, fmt))
    tool.to_date_time.setDateTime(QDateTime.fromString(DATA_TO, fmt))


def _tab_index(tab_widget, title):
    for i in range(tab_widget.count()):
        if tab_widget.tabText(i) == title:
            return i
    titles = [tab_widget.tabText(i) for i in range(tab_widget.count())]
    raise LookupError(f"no tab {title!r}; available: {titles}")


def _load_obsid(ctx, tool, obsid, wait_ms=4000):
    """Pick `obsid` in the combobox and wait for its plot."""
    tool.combobox_obsid.setCurrentIndex(_obsid_index(tool.combobox_obsid, obsid))
    ctx.wait(wait_ms)
    _set_range(tool)
    ctx.wait(800)


def _reload_from_db(ctx, tool):
    """Force a re-read of w_levels_logger the way a user would: switch obsid
    away and back (load_obsid_and_init() reuses its buffer otherwise)."""
    _load_obsid(ctx, tool, OTHER_OBSID, wait_ms=3000)
    _load_obsid(ctx, tool, OBSID)


def _toplevel_by_title(prefix):
    for widget in QApplication.topLevelWidgets():
        if widget.isVisible() and widget.windowTitle().startswith(prefix):
            return widget
    return None


# --- database helpers -------------------------------------------------


def _calculate_w_levels():
    conn = sqlite3.connect(DB, timeout=30)
    try:
        filled = conn.execute(
            "SELECT count(h_toc), count(level_masl) FROM w_levels"
        ).fetchone()
        # _revert_w_levels() nulls both columns again, so refuse to run at all
        # if the shipped database ever starts carrying values here.
        if filled != (0, 0):
            raise RuntimeError(
                f"w_levels already has {filled} non-null h_toc/level_masl;"
                " this scene may only run on a database where both are empty"
            )
        with conn:
            conn.execute(CALC_W_LEVELS, (OBSID,))
    finally:
        conn.close()


def _revert_w_levels():
    conn = sqlite3.connect(DB, timeout=30)
    try:
        with conn:
            conn.execute(REVERT_W_LEVELS, (OBSID,))
        filled = conn.execute(
            "SELECT count(h_toc), count(level_masl) FROM w_levels"
        ).fetchone()
    finally:
        conn.close()
    if filled != (0, 0):
        raise RuntimeError(f"w_levels not restored: {filled} non-null h_toc/level_masl")


def _insert_duplicate_rows():
    """Drop the unique index (it forbids exactly the rows we need), then add
    six twins of existing instants with the seconds cut off the timestamp."""
    conn = sqlite3.connect(DB, timeout=30)
    try:
        with conn:
            conn.execute(f"DROP INDEX IF EXISTS {UNIQUE_INDEX}")
        with conn:
            conn.execute(INSERT_DUPES, (0.0, OBSID, 4000))  # redundant twins
            conn.execute(INSERT_DUPES, (5.0, OBSID, 12000))  # conflicting twins
    finally:
        conn.close()


def _remove_duplicate_rows():
    """Delete the inserted rows (the only ones with a 16-character date_time),
    recreate the unique index and verify the table is back to its old size."""
    conn = sqlite3.connect(DB, timeout=30)
    try:
        with conn:
            conn.execute(
                "DELETE FROM w_levels_logger WHERE obsid = ? AND length(date_time) <> 19",
                (OBSID,),
            )
            conn.execute(CREATE_UNIQUE_INDEX)
        rows = conn.execute("SELECT count(*) FROM w_levels_logger").fetchone()[0]
        indexes = [
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'index'"
            ).fetchall()
        ]
    finally:
        conn.close()
    if rows != EXPECTED_ROWS or UNIQUE_INDEX not in indexes:
        raise RuntimeError(
            f"w_levels_logger not restored: {rows} rows (expected {EXPECTED_ROWS}),"
            f" unique index present: {UNIQUE_INDEX in indexes}"
        )


# --- figure blocks ----------------------------------------------------


def _duplicate_figures(ctx, tool):
    try:
        _insert_duplicate_rows()
        _reload_from_db(ctx, tool)
        ctx.grab(tool, FIG_DUPES)

        _button(tool, "Resolve duplicates").click()
        ctx.wait(1000)
        dlg = _toplevel_by_title("Resolve duplicate timestamps")
        if dlg is None:
            ctx.errors[FIG_RESOLVE] = "resolve duplicates dialog did not appear"
        else:
            # The dialog opens 1210x480: the conflict bucket's long
            # single-line explanation sets that width (it cannot be made
            # narrower), and the spare height is absorbed by the header
            # label, so only the height is trimmed here.
            dlg.resize(dlg.width(), 300)
            ctx.wait(400)
            ctx.grab(dlg, FIG_RESOLVE)
            dlg.close()
            ctx.wait(300)
    finally:
        _remove_duplicate_rows()
    _reload_from_db(ctx, tool)


def _fill_ref_series_dialog(ctx, delay_ms=1200):
    """Fill the modal Reference series configuration dialog with
    w_levels.meas for OW100 and accept it (RefSeriesDialog is opened with
    exec(), so this has to be scheduled before the + Add click)."""

    def _do():
        dlg = QApplication.activeModalWidget()
        if dlg is None:
            ctx.errors[FIG_REF] = "reference series dialog did not appear"
            return
        _set_combo(dlg.table_combo, "w_levels")
        ctx.wait(400)
        _set_combo(dlg.ycol_combo, "meas")
        _set_combo(dlg.style_combo, "line+marker")
        _button(dlg, "+ Add filter").click()
        ctx.wait(600)
        row = dlg.findChildren(_FilterRow)[-1]
        row.set_col("obsid")
        ctx.wait(400)
        row.set_selected_values([OBSID])
        dlg.label_edit.setText(f"Manual measurements {OBSID}")
        ctx.wait(200)
        dlg.accept()

    QTimer.singleShot(delay_ms, _do)


def _reference_series_figure(ctx, tool):
    dock = ctx.find_child(tool, "ref_series_dock")
    dock.show()
    ctx.wait(600)

    _fill_ref_series_dialog(ctx)
    _button(dock, "+ Add").click()
    ctx.wait(2500)
    ctx.grab(tool, FIG_REF)

    # Leave the editor as it was found: drop the reference series again and
    # hide the dock (the series is also stored in the in-memory project
    # settings, never written to the .qgz on disk).
    ref_list = dock.findChildren(QListWidget)[0]
    if ref_list.count():
        ref_list.setCurrentRow(0)
        _button(dock, "Remove").click()
        ctx.wait(500)
    dock.hide()


def scene(ctx):
    _calculate_w_levels()
    try:
        tool = ctx.open_action("wlvlloggcalibrate")
        tool.resize(1500, 900)
        ctx.wait(800)

        _load_obsid(ctx, tool, OBSID)
        ctx.grab(tool, "edit_loggereditor_overview")

        tab_widget = ctx.find_child(tool, "tab_widget")
        tab_widget.setCurrentIndex(_tab_index(tab_widget, "Adjust level"))
        tool.logger_elevation.setText(LOGGER_ELEVATION)
        ctx.wait(500)
        ctx.grab(tab_widget, "edit_loggereditor_adjust_level")

        tab_widget.setCurrentIndex(_tab_index(tab_widget, "Series"))
        ctx.wait(1500)
        ctx.grab(tab_widget, "edit_loggereditor_series_tab")

        tab_widget.setCurrentIndex(_tab_index(tab_widget, "Adjust level"))
        tool.logger_elevation.setText("")
        ctx.wait(500)

        _duplicate_figures(ctx, tool)
        _reference_series_figure(ctx, tool)
    finally:
        _revert_w_levels()
