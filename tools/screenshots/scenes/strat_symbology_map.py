"""Stratigraphy symbology (bars) applied on the map.

Opens the same non-modal StratSymbology dialog as
utils_strat_symbology_dialog (db_utils.py), but here the goal is to grab the
map canvas *after* clicking OK -- the "Midvatten strat symbology" group with
coloured bars beside the points that have stratigraphy. dem_3006's grey
fill would otherwise make the bars hard to read, so every layer named
dem_3006 is unchecked in the layer tree for this one grab and restored to
its previous state afterwards (the build's tutorial project can carry more
than one dem_3006 raster if make_project.py ran more than once against it,
so this loops over QgsProject.instance().mapLayersByName rather than
assuming a single match); the canvas is zoomed to the extent of the
obs_p_w_strat points (the Pz* cluster) so the bars are legible, then
restored to whatever extent the previous scene left behind so later scenes
see the same project state as before this one ran.
"""
from qgis.core import QgsProject

FIGURES = ["utils_strat_symbology_map"]


def scene(ctx):
    root = QgsProject.instance().layerTreeRoot()
    canvas = ctx.iface.mapCanvas()
    previous_extent = canvas.extent()

    dlg = ctx.open_action("load_strat_symbology")
    ctx.wait(300)
    dlg.bars_groupbox.setChecked(True)
    dlg.ok_button.click()
    ctx.wait(2000)

    dem_nodes = [
        root.findLayer(lyr.id())
        for lyr in QgsProject.instance().mapLayersByName("dem_3006")
    ]
    dem_nodes = [n for n in dem_nodes if n is not None]
    dem_previous_checked = {n: n.itemVisibilityChecked() for n in dem_nodes}
    for n in dem_nodes:
        n.setItemVisibilityChecked(False)

    strat_extent = ctx.layer("obs_p_w_strat").extent()
    strat_extent.scale(1.3)
    canvas.setExtent(strat_extent)
    canvas.refresh()
    ctx.wait(2500)

    ctx.grab(canvas, "utils_strat_symbology_map")

    group = root.findGroup("Midvatten strat symbology")
    if group is not None:
        root.removeChildNode(group)
    for n, was_checked in dem_previous_checked.items():
        n.setItemVisibilityChecked(was_checked)
    canvas.setExtent(previous_extent)
    canvas.refresh()
    ctx.wait(300)
    dlg.close()
    ctx.wait(300)
