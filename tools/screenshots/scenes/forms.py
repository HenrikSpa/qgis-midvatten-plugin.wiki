"""obs_points attribute form (incl. the Screens relation tab), and the tutorial map."""
from qgis.gui import QgsAttributeDialog
from qgis.PyQt.QtWidgets import QTabWidget

FIGURES = [
    "getting_started_obs_points_form",
    "getting_started_obs_points_form_screens",
    "home_tutorial_map",
]


def scene(ctx):
    layer = ctx.layer("obs_points")
    # PW1001 (a piezometer), not OW100 (a dug well): only piezometers have
    # rows in the `screen` table in the tutorial data, so OW100's Screens
    # relation tab would render empty.
    feature = next(layer.getFeatures("obsid='PW1001'"))
    # iface.openFeatureForm() proved unreliable to grab headlessly (no
    # visible/active top-level window shows up in time), so build the same
    # dialog QGIS uses internally and control it directly.
    dialog = QgsAttributeDialog(layer, feature, False, ctx.iface.mainWindow())
    dialog.show()
    ctx.wait(800)
    ctx.grab(dialog, "getting_started_obs_points_form")

    # The container is named "screens" in the English editFormConfig
    # (definitions/obs_points.qml) but the tutorial database's locale is
    # sv_SE (tools/tutorial_data/build.py), so LoadLayers loads
    # obs_points_sv.qml instead, where the same container is named
    # "filter" (definitions/obs_points_sv.qml) even though its tab label is
    # untranslated relation name "Screens" is not shown -- match both.
    tab_widgets = dialog.findChildren(QTabWidget)
    screens_tab = None
    for tw in tab_widgets:
        for i in range(tw.count()):
            label = tw.tabText(i)
            if "creen" in label or label.lower() == "filter":
                screens_tab = (tw, i)
                break
        if screens_tab:
            break
    if screens_tab is None:
        raise LookupError("no relation tab with 'Screens'/'filter' in its label found")
    tw, index = screens_tab
    tw.setCurrentIndex(index)
    ctx.wait(500)
    ctx.grab(dialog, "getting_started_obs_points_form_screens")
    dialog.reject()

    ctx.activate("obs_points")
    layer.selectAll()
    ctx.iface.mapCanvas().zoomToSelected(layer)
    layer.removeSelection()
    ctx.wait(1000)
    ctx.grab(ctx.iface.mapCanvas(), "home_tutorial_map")
