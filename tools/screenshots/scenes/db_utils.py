"""Database management and Utilities scenes.

db_new_postgis_dialog: NewPostgisDbDialog(...).exec() blocks like the
NewSpatialiteDbDialog captured in create_db.py, so the capture is scheduled
with grab_modal() before triggering the action. new_postgis_db() is
decorated with @db_utils.if_connection_ok, which -- despite the name --
only checks that *some* database connection from the current project
settings works, not that it is a PostGIS one; with the tutorial SpatiaLite
db already open the check passes and the dialog opens normally.

db_backup_message: zip_db's callback (db_utils.backup_db()) runs directly,
no window -- triggered via _dispatch like export.py's non-modal actions,
then the QGIS message bar is grabbed. The zip file backup_db() writes next
to the open db file is removed afterwards so the build dir stays clean.

utils_strat_symbology_dialog and utils_list_of_values: both StratSymbology
and ValuesFromSelectedFeaturesGui are plain non-modal QDialogs (tool.show()
only, never .exec() -- confirmed in tools/strat_symbology.py and
tools/column_values_from_selected_features.py), so both are opened with the
normal ctx.open_action() path, not grab_modal().

utils_data_domain_layers and utils_data_tables_layers: LoadLayers(...) with
the Midvatten_data_domains / Midvatten_data_tables group names loads a new
top-level group into the Layers panel and returns immediately (no window),
so it too goes through _dispatch directly. The new group is expanded before
the grab and removed afterwards so later scenes see the same project state
as before this one ran.
"""
from pathlib import Path

from qgis.core import QgsProject
from qgis.PyQt.QtWidgets import QApplication

FIGURES = [
    "db_new_postgis_dialog",
    "db_backup_message",
    "utils_strat_symbology_dialog",
    "utils_list_of_values",
    "utils_data_domain_layers",
    "utils_data_tables_layers",
]


def _trigger_action(ctx, action_id):
    spec = next(s for s in ctx.plugin._actions_manifest if s.id == action_id)
    ctx.plugin._dispatch(spec)


def _grab_layers_group(ctx, group_name, figure):
    root = QgsProject.instance().layerTreeRoot()
    group = root.findGroup(group_name)
    if group is None:
        raise RuntimeError(f"{figure}: group {group_name!r} was not loaded")
    group.setExpanded(True)
    ctx.wait(300)
    panel = ctx.iface.layerTreeView().parentWidget()
    ctx.grab(panel, figure)
    root.removeChildNode(group)


def scene(ctx):
    # -- db_new_postgis_dialog ------------------------------------------
    # grab_modal's own callback rejects the dialog while exec() is still
    # blocking open_action()'s dispatch call; by the time open_action()
    # looks for a new visible top-level window (its post-dispatch check,
    # same as create_db.py's getting_started_new_db_dialog) the dialog is
    # already closed, so it always raises here -- expected and harmless,
    # but it must not be allowed to abort the rest of this multi-figure
    # scene the way an unhandled exception would.
    ctx.grab_modal("db_new_postgis_dialog")
    try:
        ctx.open_action("new_postgis_db")
    except RuntimeError:
        pass
    ctx.wait(300)

    # -- db_backup_message ------------------------------------------------
    # backup_db() writes a timestamped zip next to the open db file, named
    # from the db path + a minute-resolution timestamp -- not predictable
    # enough to build the exact name up front. Snapshot the build dir
    # before triggering the backup and diff afterwards instead of a glob,
    # so cleanup can never sweep up an unrelated .zip a future scene
    # happens to also drop in tutorial_data/build/.
    build_dir = Path("/wiki/tutorial_data/build")
    before = set(build_dir.iterdir())
    _trigger_action(ctx, "zip_db")
    ctx.wait(500)
    QApplication.processEvents()
    ctx.grab(ctx.iface.messageBar(), "db_backup_message")
    new_zips = [p for p in set(build_dir.iterdir()) - before if p.suffix == ".zip"]
    if len(new_zips) != 1:
        raise RuntimeError(
            f"db_backup_message: expected exactly one new .zip in {build_dir}, found {new_zips}"
        )
    new_zips[0].unlink()

    # -- utils_strat_symbology_dialog -------------------------------------
    dlg = ctx.open_action("load_strat_symbology")
    ctx.wait(300)
    ctx.grab(dlg, "utils_strat_symbology_dialog")
    dlg.close()
    ctx.wait(300)

    # -- utils_list_of_values ----------------------------------------------
    ctx.select("obs_points", "obsid IN ('OW100','PW1001','Pz0917','Pz0918','Pz1005')")
    ctx.activate("obs_points")
    dlg = ctx.open_action("list_of_values_from_selected_features")
    ctx.wait(300)
    ctx.grab(dlg, "utils_list_of_values")
    dlg.close()
    ctx.layer("obs_points").removeSelection()
    ctx.wait(300)

    # -- utils_data_domain_layers -------------------------------------------
    _trigger_action(ctx, "load_data_domains")
    ctx.wait(1500)
    _grab_layers_group(ctx, "Midvatten_data_domains", "utils_data_domain_layers")

    # -- utils_data_tables_layers -------------------------------------------
    _trigger_action(ctx, "load_data_tables")
    ctx.wait(1500)
    _grab_layers_group(ctx, "Midvatten_data_tables", "utils_data_tables_layers")
