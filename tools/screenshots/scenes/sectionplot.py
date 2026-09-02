"""The section plot: the dock's Settings tab, a drawn section with well screens,
and a section with the TEM inversion painted.

How this scene drives the tool:

* SectionPlot is a QDockWidget whose show() does all the work -- it validates
  the selection, builds the plot data and calls draw_plot() -- so
  ctx.open_action("plot_section") returns a dock that is already showing a
  finished section.

* It requires the active layer to be a line layer with exactly one selected
  feature, plus (optionally) a selection in obs_points. The section line is
  obs_lines 'vlf02' (1389 m), the only tutorial line that also has tem_data
  and a profile_images row. The six obs_points are the ones within 400 m of
  that line -- they project onto section metres 276..705 and all of them have
  stratigraphy, screen and w_levels rows.

* midvatten_defs stores "secplotlocation" as a plain int (8) and
  create_new_plot() calls iface.addDockWidget(max(secplotlocation, 1), self).
  On PyQt6/Qt6 QgisInterface.addDockWidget() rejects a plain int and wants a
  Qt.DockWidgetArea member, so the same wrapper the settings scene uses is
  installed here for the duration of the scene (in the scene, not in the
  read-only plugin repo).

* The dock lands in the bottom dock area, which is far too short for a
  readable figure, so QMainWindow.resizeDocks() gives it a usable height
  before anything is grabbed. Nothing is floated: the docked layout is what a
  user actually sees.

* Two settings have to be in settingsdict *before* the tool opens rather than
  set on the widgets afterwards, because create_new_plot() fetches its data
  once and only draw_plot() re-reads the widgets:
    - secplotscreentext ("screenshort") -- the screen label texts are fetched
      by _get_screen_text_data() during create_new_plot(), so picking the
      column afterwards and pressing Replot draws no labels.
    - secplot_tem_model_name -- fill_tem() only offers inversions belonging to
      the selected line feature and restores the saved choice, so seeding it
      makes the first draw already show the TEM section.
  Both are put back afterwards; settingsdict lives in the in-memory project
  only and the database is read-only here.

* The TEM figure keeps the same line and obs_points selection as the other
  two, so the boreholes stand on top of the resistivity section. That only
  works because tools/tutorial_data/build.py now generates the TEM soundings
  (and the DEM and the profile image) from site_elevation() -- the mean
  ground level of the tutorial obs_points, 316 masl -- instead of the old
  fixed ~40-45 m, which used to put the colour section 265 m below the bars.
"""
from qgis.PyQt.QtCore import Qt

FIGURES = [
    "plots_section_dialog",
    "plots_section_screens",
    "plots_section_tem",
]

SECTION_LINE = "vlf02"
# obs_points within 400 m of obs_lines 'vlf02', ordered along the section.
SECTION_OBSIDS = ("Pz1046", "Pz1203", "Pz1042", "Pz1045", "Pz1044", "Pz1043")
TEM_INVERSION = "tutorial_inversion"

DOCK_HEIGHT = 820

# Collapsible groups opened for the Settings figure, so it shows real controls
# instead of six collapsed headers.
EXPANDED_GROUPS = ("wlvl_groupbox", "bar_groupbox")


def _obsid_expression(obsids):
    return "obsid IN ({})".format(", ".join(f"'{o}'" for o in obsids))


def _tab_index(tab_widget, title):
    for i in range(tab_widget.count()):
        if tab_widget.tabText(i) == title:
            return i
    titles = [tab_widget.tabText(i) for i in range(tab_widget.count())]
    raise LookupError(f"no tab {title!r}; available: {titles}")


def _open_section_plot(ctx, settings):
    """Seed settingsdict, open the tool, restore settingsdict."""
    settingsdict = ctx.plugin.ms.settingsdict
    previous = {key: settingsdict[key] for key in settings}
    settingsdict.update(settings)

    # set_location() (wired to dockLocationChanged) stores the *enum* member
    # QDockWidget.dockWidgetArea() returns into settingsdict["secplotlocation"],
    # where midvatten_defs promises a plain int. The next open then dies in
    # max(secplotlocation, 1) because Qt6 enums are not ordered against int, so
    # normalise it back before every open. Not restored afterwards: an int is
    # the documented type for this key.
    location = settingsdict["secplotlocation"]
    settingsdict["secplotlocation"] = getattr(location, "value", location)

    original_add_dock_widget = ctx.iface.addDockWidget

    def patched_add_dock_widget(area, dock, *args, **kwargs):
        if isinstance(area, int) and not isinstance(area, Qt.DockWidgetArea):
            area = Qt.DockWidgetArea(area)
        return original_add_dock_widget(area, dock, *args, **kwargs)

    ctx.iface.addDockWidget = patched_add_dock_widget
    try:
        dock = ctx.open_action("plot_section")
    finally:
        ctx.iface.addDockWidget = original_add_dock_widget
        settingsdict.update(previous)

    ctx.main_window().resizeDocks([dock], [DOCK_HEIGHT], Qt.Orientation.Vertical)
    ctx.wait(1500)
    return dock


def scene(ctx):
    ctx.select("obs_lines", f"obsid = '{SECTION_LINE}'")
    ctx.activate("obs_lines")
    ctx.select("obs_points", _obsid_expression(SECTION_OBSIDS))

    dock = _open_section_plot(ctx, {"secplotscreentext": "screenshort"})
    tab_widget = ctx.find_child(dock, "tab_widget")

    tab_widget.setCurrentIndex(_tab_index(tab_widget, "Settings"))
    for group_name in EXPANDED_GROUPS:
        ctx.find_child(dock, group_name).setCollapsed(False)
    ctx.wait(1000)
    # The settings panel is a ~420 px column inside a 1300 px wide dock and it
    # is taller than the dock, so grabbing the whole dock would be mostly empty
    # space with the panel cut off at the bottom. Grab the panel widget itself
    # instead. Its layout hint leaves ~360 px of blank filler below the last
    # group box, so it is pinned to the bottom of that group for the grab and
    # released again straight afterwards.
    panel = ctx.find_child(dock, "settingswidget")
    last_group = ctx.find_child(dock, "plots_groupbox")
    content_bottom = last_group.mapTo(panel, last_group.rect().bottomLeft()).y()
    panel.setFixedHeight(content_bottom + 8)
    ctx.wait(300)
    ctx.grab(panel, "plots_section_dialog")
    panel.setMinimumHeight(0)
    panel.setMaximumHeight(16777215)
    ctx.wait(300)

    tab_widget.setCurrentIndex(_tab_index(tab_widget, "Plot"))
    ctx.wait(1000)
    ctx.grab(dock, "plots_section_screens")

    dock.close()
    ctx.wait(500)

    # Re-opened rather than redrawn: fill_tem() offers the inversions of the
    # selected line feature and create_new_plot() is what applies the seeded
    # secplot_tem_model_name.
    # No screenshort text this time: with the TEM section stretching the y-axis
    # to ~64 m the screen labels collide with the obsid labels, and the screens
    # figure above already documents them.
    dock = _open_section_plot(ctx, {"secplot_tem_model_name": TEM_INVERSION})
    tab_widget = ctx.find_child(dock, "tab_widget")
    tab_widget.setCurrentIndex(_tab_index(tab_widget, "Plot"))
    ctx.wait(1000)
    ctx.grab(dock, "plots_section_tem")

    dock.close()
    ctx.wait(300)
    ctx.layer("obs_lines").removeSelection()
    ctx.layer("obs_points").removeSelection()
