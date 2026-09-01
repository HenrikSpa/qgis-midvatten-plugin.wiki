"""Hero figure: QGIS main window with Midvatten menu open over the tutorial map."""
FIGURES = ["home_main_window", "home_midvatten_menu"]


def scene(ctx):
    mw = ctx.main_window()
    ctx.wait(1000)
    ctx.grab(mw, "home_main_window")
    menu = ctx.plugin.menu
    pos = mw.menuBar().actionGeometry(menu.menuAction()).bottomLeft()
    menu.popup(mw.menuBar().mapToGlobal(pos))
    ctx.wait(600)
    ctx.grab(mw, "home_midvatten_menu", compose=True)
    menu.hide()
