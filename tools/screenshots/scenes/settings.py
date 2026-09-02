"""Midvatten Settings dock: DB, TSplot and Piper tabs, populated from tutorial.sqlite."""
from qgis.PyQt.QtCore import Qt

FIGURES = ["settings_dock_db", "settings_dock_tsplot", "settings_dock_piper"]

TAB_INDEX = {"db": 0, "tsplot": 1, "piper": 4}


def scene(ctx):
    # midvatten_defs.py stores "settingslocation" as a plain int (1) and
    # midvsettingsdialog.py:148 calls
    # `self.iface.addDockWidget(max(settingslocation, 1), self)`. On
    # PyQt6/Qt6, QgisInterface.addDockWidget() rejects a plain int and wants
    # a real Qt.DockWidgetArea enum member, so plugin.setup() raises a
    # TypeError while constructing the dock. Work around it here (in the
    # screenshot scene, not the read-only plugin repo) by wrapping
    # addDockWidget so a bare int is coerced to the matching enum member.
    original_add_dock_widget = ctx.iface.addDockWidget

    def patched_add_dock_widget(area, dock, *args, **kwargs):
        if isinstance(area, int) and not isinstance(area, Qt.DockWidgetArea):
            area = Qt.DockWidgetArea(area)
        return original_add_dock_widget(area, dock, *args, **kwargs)

    ctx.iface.addDockWidget = patched_add_dock_widget
    try:
        ctx.plugin.setup()
    finally:
        ctx.iface.addDockWidget = original_add_dock_widget

    dock = ctx.plugin.midvsettingsdialog
    dock.select_last_settings()
    ctx.wait(500)
    tab_widget = ctx.find_child(dock, "tab_widget")

    tab_widget.setCurrentIndex(TAB_INDEX["db"])
    ctx.grab(dock, "settings_dock_db")

    # A fresh session has no "last selected" TS table/piper parameters
    # saved, so those combo boxes come up empty by default. Pick sensible
    # tutorial-data values so the figures show a populated, working dock
    # rather than the first-run placeholder state.
    dock.list_of_tables.setCurrentText("w_levels")
    ctx.wait(200)
    dock.list_of_columns.setCurrentText("level_masl")
    tab_widget.setCurrentIndex(TAB_INDEX["tsplot"])
    ctx.wait(300)
    ctx.grab(dock, "settings_dock_tsplot")

    piper_params = {
        "param_cl": "Cl",
        "param_hco3": "Alcalinity, HCO3",
        "param_so4": "SO4",
        "param_na": "Na",
        "param_k": "K",
        "param_ca": "Ca",
        "param_mg": "Mg",
    }
    for widget_name, value in piper_params.items():
        getattr(dock, widget_name).setCurrentText(value)
    tab_widget.setCurrentIndex(TAB_INDEX["piper"])
    ctx.wait(300)
    ctx.grab(dock, "settings_dock_piper")

    # close_tools() only closes top-level windows, so this docked widget
    # would otherwise stay open (and visible) for later scenes. Hide it
    # explicitly once this scene's figures are captured.
    dock.hide()
