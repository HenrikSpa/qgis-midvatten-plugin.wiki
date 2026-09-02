"""The five stand-alone plot tools: time series, scatter (XY), stratigraphy,
Piper diagram and the Custom plot generator (plus its "Fix style files" modal).

The section plot lives in its own scene module (sectionplot.py) because it is a
dock widget with a very different driving pattern.

Notes on how this scene drives the tools:

* TimeSeriesPlot, XYPlot and PiperPlot are not widgets at all -- each one just
  builds a matplotlib figure and calls fig.show(), so the thing to screenshot
  is the figure manager's window. ctx.open_action() already falls back to "the
  largest new visible top-level window" whenever plugin._open_tools holds no
  QWidget for the action, which is exactly what those windows are. They come up
  at matplotlib's default 640x480, which is too small for a wiki figure, so
  each one is resized and given time to redraw before it is grabbed.

* All three read their table/column choice from ms.settingsdict, which the
  Settings dock writes. The values used here are set on settingsdict directly
  (the same keys the dock's own slots assign) so the figures do not depend on
  whether the settings scene ran first in the same QGIS session, and they are
  restored afterwards. Nothing is written to the project file.

  The time series and scatter values are just midvatten_defs defaults
  (w_levels.level_masl and seismic_data length/ground/bedrock). The Piper ones
  are not: the shipped defaults are the Swedish parameter names
  ("Klorid, Cl", "Alkalinitet, HCO3", ...) while the tutorial database uses
  English ones ("Cl", "Alcalinity, HCO3", ...), so without setting them the
  Piper query matches nothing and the plot comes up empty.

* The Piper legend is rebuilt before the grab, to work around a plugin bug:
  PiperPlot.add_legend() (tools/piper.py) walks *all* of ax.lines -- which by
  then also holds the triangle edges and the dotted grid drawn by
  add_axes_edges()/add_grid(), whose auto-assigned labels are "_child0",
  "_child1", ... -- and hands them to ax.legend() as explicit handles. Explicit
  handles bypass matplotlib's usual "skip labels starting with _" filtering, so
  the shipped legend lists eleven "_childN" rows next to the four real marker
  types. _clean_piper_legend() below re-creates the legend from the same axes
  with the underscored handles dropped, keeping the plugin's own ncol=4,
  fontsize and transparent frame. Remove it once add_legend() filters
  underscored labels itself (see task-14-report.md).

* Stratigraphy opens a plain non-modal QDialog titled "Identify Results"
  (500x250 by design, widened here so four boreholes are legible).

* CustomPlot is a persistent QMainWindow, so ctx.open_action() returns it from
  plugin._open_tools. Its tab 1 is filled the way a user would -- pick a table,
  x/y columns and a filter column, then select obsids in the filter list --
  and "Plot chart" is clicked so the embedded canvas shows a real plot.

* MatplotlibStyles.fix_styles() opens _FixStylesDialog with exec(), so the
  capture is scheduled with ctx.grab_modal() *before* the button is clicked.
  The dialog only lists .mplstyle files; MatplotlibStyles always writes the
  Midvatten default style into the stylelib on construction, so the list is
  never empty. grab_modal closes it with reject(), which never touches a file
  (only "Fix selected" rewrites styles).

Everything here only reads the tutorial database.
"""
import matplotlib.pyplot as plt
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QWidget

FIGURES = [
    "plots_tsplot",
    "plots_xyplot",
    "plots_stratigraphy",
    "plots_piper",
    "plots_custom_dialog",
    "plots_custom_fix_styles",
]

# obs_points for the time series plot: three piezometers whose computed
# level_masl in w_levels spans the same 317-321 m range, so all three curves
# are readable in one plot (OW100 sits at ~41 m and PW1001 at ~315 m, which
# would flatten everything against the axes).
TS_OBSIDS = ("Pz0903", "Pz0915", "Pz0916")
# obs_lines with rows in seismic_data (the default xytable).
XY_OBSIDS = ("S1", "S2", "S3")
# Four piezometers with a decent number of stratigraphy layers each.
STRAT_OBSIDS = ("Pz0903", "Pz0905", "Pz0917", "Pz0918")
# obs_points whose w_qual_lab rows have all seven Piper parameters for at least
# one sampling date, picked to cover four different obs_points.type values
# (piper_markers defaults to "type", so type is what the legend shows).
PIPER_OBSIDS = ("OW100", "PW1001", "PW1002", "Pz0905", "Pz0917", "Pz1016", "RG 1")

TS_SETTINGS = {"tstable": "w_levels", "tscolumn": "level_masl", "tsdotmarkers": 0,
               "tsstepplot": 0}
XY_SETTINGS = {"xytable": "seismic_data", "xy_xcolumn": "length",
               "xy_y1column": "ground", "xy_y2column": "bedrock",
               "xy_y3column": "", "xydotmarkers": 0}
PIPER_SETTINGS = {"piper_cl": "Cl", "piper_hco3": "Alcalinity, HCO3",
                  "piper_so4": "SO4", "piper_na": "Na", "piper_k": "K",
                  "piper_ca": "Ca", "piper_mg": "Mg", "piper_markers": "type"}


def _obsid_expression(obsids):
    return "obsid IN ({})".format(", ".join(f"'{o}'" for o in obsids))


def _apply_settings(ctx, settings):
    """Set plot settings the way the Settings dock's own slots do and return
    the previous values so the caller can put them back."""
    settingsdict = ctx.plugin.ms.settingsdict
    previous = {key: settingsdict[key] for key in settings}
    settingsdict.update(settings)
    return previous


def _figure_window(ctx, action_id, figure, width, height, select=None,
                   layer_name="obs_points", settings=None, before_grab=None):
    """Run a matplotlib-only plot action and grab its figure window."""
    if select:
        ctx.select(layer_name, _obsid_expression(select))
        ctx.activate(layer_name)
    previous = _apply_settings(ctx, settings) if settings else None
    try:
        window = ctx.open_action(action_id)
    finally:
        if previous is not None:
            ctx.plugin.ms.settingsdict.update(previous)
    window.resize(width, height)
    ctx.wait(1500)  # let the canvas re-draw at the new size
    if before_grab is not None:
        before_grab(ctx, window)
    ctx.grab(window, figure)
    window.close()
    ctx.wait(300)


def _figure_canvas(window):
    """The FigureCanvas inside a matplotlib figure-manager window (the window
    class itself carries no .canvas attribute)."""
    for child in window.findChildren(QWidget):
        if hasattr(child, "figure") and hasattr(child, "draw"):
            return child
    raise LookupError(f"no matplotlib canvas inside {window.windowTitle()!r}")


def _clean_piper_legend(ctx, window):
    """Drop the plugin's "_childN" legend rows (see the module docstring).

    Rebuilt from get_legend_handles_labels(), which already filters labels
    starting with "_", deduplicated per label, and given back the properties
    add_legend() set: four columns, 10 pt text and an unfilled frame.
    """
    canvas = _figure_canvas(window)
    axes = canvas.figure.axes[0]
    handles, labels = axes.get_legend_handles_labels()
    # One marker is drawn per sample, all carrying their obs_points.type as the
    # label, so deduplicate on first occurrence the way add_legend() does.
    unique = {}
    for handle, label in zip(handles, labels):
        unique.setdefault(label, handle)
    legend = axes.legend(list(unique.values()), list(unique), ncol=4)
    legend.set_draggable(True)
    legend.get_frame().set_fill(False)
    for text in legend.get_texts():
        text.set_fontsize(10)
    canvas.draw()
    ctx.wait(500)
    return list(unique)


def _custom_plot_figures(ctx):
    tool = ctx.open_action("plot_sqlite")
    tool.resize(1400, 900)
    ctx.wait(500)

    tool.tab1_table.setCurrentText("w_levels")
    ctx.wait(400)
    tool.tab1_xcol.setCurrentText("date_time")
    tool.tab1_ycol.setCurrentText("level_masl")
    tool.tab1_plot_type.setCurrentText("line")
    tool.tab1_filtercol1.setCurrentText("obsid")
    ctx.wait(600)  # populating tab1_filter1 hits the database
    for obsid in ("Pz0917", "Pz0918", "Pz0919"):
        for item in tool.tab1_filter1.findItems(obsid, Qt.MatchFlag.MatchExactly):
            item.setSelected(True)
    ctx.wait(300)

    tool.plot_chart_q_push_button.click()
    ctx.wait(2500)
    ctx.grab(tool, "plots_custom_dialog")

    # styles_settings is collapsed by default; the Fix styles button has to be
    # visible for the figure to make sense as a documented click path.
    tool.styles_settings.setChecked(True)
    ctx.wait(300)
    ctx.grab_modal("plots_custom_fix_styles")
    tool.fix_styles_button.click()
    ctx.wait(500)


def scene(ctx):
    _figure_window(ctx, "plot_timeseries", "plots_tsplot", 900, 560,
                   select=TS_OBSIDS, settings=TS_SETTINGS)

    _figure_window(ctx, "plot_xy", "plots_xyplot", 900, 560,
                   select=XY_OBSIDS, layer_name="obs_lines",
                   settings=XY_SETTINGS)
    ctx.layer("obs_lines").removeSelection()

    ctx.select("obs_points", _obsid_expression(STRAT_OBSIDS))
    ctx.activate("obs_points")
    dlg = ctx.open_action("plot_stratigraphy")
    dlg.resize(1000, 620)
    ctx.wait(800)
    ctx.grab(dlg, "plots_stratigraphy")
    dlg.close()
    ctx.wait(300)

    _figure_window(ctx, "plot_piper", "plots_piper", 1000, 800,
                   select=PIPER_OBSIDS, settings=PIPER_SETTINGS,
                   before_grab=_clean_piper_legend)

    # The three stand-alone figures above are done with; drop them from
    # pyplot's registry before the custom plot creates its own embedded one.
    plt.close("all")

    _custom_plot_figures(ctx)
    ctx.layer("obs_points").removeSelection()
