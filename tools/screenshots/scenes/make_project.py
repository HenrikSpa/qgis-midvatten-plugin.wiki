"""Loads default layers into a fresh project, adds the DEM, saves the tutorial .qgz."""
from qgis.core import QgsProject, QgsRasterLayer
from qgis.PyQt.QtWidgets import QDockWidget
from midvatten.tools.loadlayers import LoadLayers

FIGURES = ["getting_started_layers_panel"]
PROJECT = "/wiki/tutorial_data/build/midvatten_tutorial.qgz"


def scene(ctx):
    LoadLayers(ctx.iface, ctx.plugin.ms.settingsdict)
    ctx.wait(1500)
    dem = QgsRasterLayer("/wiki/tutorial_data/build/dem/dem_3006.tif", "dem_3006")
    QgsProject.instance().addMapLayer(dem, False)
    QgsProject.instance().layerTreeRoot().insertLayer(-1, dem)
    ctx.activate("obs_points")
    ctx.iface.mapCanvas().zoomToFullExtent()
    ctx.wait(1000)
    panel = ctx.iface.layerTreeView().parentWidget()
    ctx.grab(panel, "getting_started_layers_panel")
    QgsProject.instance().write(PROJECT)
