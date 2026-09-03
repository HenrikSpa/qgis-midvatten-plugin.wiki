Midvatten has nine utility tools, mostly under **Midvatten ▸ Utilities**; **About** sits in the plugin's top-level menu instead.

| You want to | Use |
|---|---|
| Load the `zz_*` lookup tables as QGIS layers | [Load data domain tables to qgis](#load-data-domain-tables-to-qgis) |
| Load the secondary data tables (loggers, geophysics, images) as QGIS layers | [Load data tables to qgis](#load-data-tables-to-qgis) |
| Style stratigraphy as rings, bars or static bars on the map | [Load stratigraphy symbology to qgis](#load-stratigraphy-symbology-to-qgis) |
| Build the layer group the Qgis2threejs plugin needs for a 3D borehole view | [Prepare 3D-data for Qgis2threejs plugin](#prepare-3d-data-for-qgis2threejs-plugin) |
| Get a row count for every table in the database, in the log | [Calculate database table row](#calculate-database-table-row) |
| Pull a list of column values out of a map selection, for example a set of obsids | [List of values from selected features](#list-of-values-from-selected-features) |
| Work around the QGIS rowid limitation on `obs_points`/`obs_lines` | [Add obs_points/obs_lines view](#add-obs_pointsobs_lines-view) |
| Clear the plugin's stored Settings-dock choices | [Reset settings](#reset-settings) |
| See the plugin version and metadata | [About](#about) |

Every example below uses the [[tutorial dataset|tutorial_data/README]]; the tables these tools read are described in [[Database-tables]].

---

### Load data domain tables to qgis
*Menu:* Midvatten ▸ Utilities ▸ Load data domain tables to qgis · *Toolbar:* no · *Requires:* a database selected in Settings

**What it does.** Loads every `zz_*` lookup/dictionary table from the database as a QGIS layer, grouped under **Midvatten_data_domains** in the layer panel. Which tables appear depends on the database — every table whose name starts with `zz_` is included.

**Steps**

1. **Midvatten ▸ Utilities ▸ Load data domain tables to qgis**.
2. The **Midvatten_data_domains** group appears, listing tables such as `zz_strat`, `zz_capacity`, `zz_capacity_plots`, `zz_screen_plots`, `zz_stratigraphy_plots`, `zz_meteoparam`, `zz_flowtype` and `zz_staff`.

   ![Layers panel after loading data domain tables](images/2.0.0/utils_data_domain_layers.png)

Use this to inspect or edit the domain values directly in QGIS attribute tables. See [[Data-domains]] for what each table means.

**Options**

None — this action takes no dialog.

**Notes and messages.** None beyond the layers appearing.

**Data written.** None in the database; adds layers and a group to the QGIS project.

---

### Load data tables to qgis
*Menu:* Midvatten ▸ Utilities ▸ Load data tables to qgis · *Toolbar:* no · *Requires:* a database selected in Settings

**What it does.** Loads the secondary, non-observation data tables as QGIS layers, grouped under **Midvatten_data_tables**: `profile_images`, `meteo`, `seismic_data`, `tem_data`, `vlf_data`, `w_logger_series`, `w_levels_logger`, `w_qual_logger`, `spatial_history`. Unlike [Load default db-layers to qgis](Database-management#load-default-db-layers-to-qgis), these are not loaded automatically because most projects do not need all of them at once.

**Steps**

1. **Midvatten ▸ Utilities ▸ Load data tables to qgis**.
2. The **Midvatten_data_tables** group appears with the nine tables above (whichever exist in the current database).

   ![Layers panel after loading data tables](images/2.0.0/utils_data_tables_layers.png)

`w_qual_logger`, `spatial_history` and `tem_data` exist in every database created with 2.0.0. A database created by Midvatten 1.x gets them through the one-time migration described on [[Upgrading a 1.x database|Upgrading-a-1.x-database]]; until that has been run they are missing and do not appear here.

**Options**

None — this action takes no dialog.

**Notes and messages.** None beyond the layers appearing.

**Data written.** None in the database; adds layers and a group to the QGIS project.

---

### Load stratigraphy symbology to qgis
*Menu:* Midvatten ▸ Utilities ▸ Load stratigraphy symbology to qgis · *Toolbar:* yes · *Requires:* a database selected in Settings

**What it does.** Builds symbology layers for `stratigraphy` — as concentric rings, bars, or static (constant-size) bars at each `obs_points` location — in a **Midvatten strat symbology** group, coloured and labelled from the `zz_stratigraphy_plots`, `zz_capacity_plots`, `zz_screen_plots` and geology-colour data-domain tables (see [[Data-domains]]).

**Steps**

1. **Midvatten ▸ Utilities ▸ Load stratigraphy symbology to qgis**. The **Stratigraphy symbology** dialog opens.

   ![Stratigraphy symbology dialog](images/2.0.0/utils_strat_symbology_dialog.png)

   ![Stratigraphy symbology (bars) on the map](images/2.0.0/utils_strat_symbology_map.png)

   Once applied, the symbology draws as coloured bars beside each observation point, showing the stratigraphy layers at that location.

2. Check **Rings**, **Bars** and/or **Static bars** for the styles you want; each is its own checkable group, so you can produce any combination.
3. For **Bars** and **Static bars**, set **Width factor** and **Height factor** to scale the drawn bar relative to its default size.
4. Check **Apply selected obsids as filter** to restrict the new layers to the observation points currently selected in the map, instead of the whole database.
5. Click **OK**.

**Options**

| Control | Meaning | Default |
|---|---|---|
| **Rings** | Draw stratigraphy as concentric rings around each point | unchecked |
| **Bars** | Draw stratigraphy as bars, scaled by depth | unchecked |
| **Bars ▸ Width factor** | Multiplier on the default bar width | `1.0` |
| **Bars ▸ Height factor** | Multiplier on the default bar height | `1.0` |
| **Static bars** | Draw stratigraphy as bars of a fixed size, independent of the map scale | unchecked |
| **Static bars ▸ Width factor** | Multiplier on the default static-bar width | `1.0` |
| **Static bars ▸ Height factor** | Multiplier on the default static-bar height | `1.0` |
| **Apply selected obsids as filter** | Only build symbology for the currently selected `obs_points`/`obs_lines` features | unchecked |

**Notes and messages.** If a symbology style fails to apply, the plugin reports *"Could not apply symbology '%s', see log message panel."* naming the style (rings, bars or static bars).

**Data written.** None in the user's data tables; creates database views used to drive the symbology, plus layers, styling and a group in the QGIS project.

---

### Prepare 3D-data for Qgis2threejs plugin
*Menu:* Midvatten ▸ Utilities ▸ Prepare 3D-data for Qgis2threejs plugin · *Toolbar:* no · *Requires:* a database selected in Settings; `obs_points` and `stratigraphy` not in edit mode if they are loaded

**What it does.** Builds a set of spatial database views — one per stratigraphy type, plus an `obs_p_for_qgsi2threejs` view — and loads them as layers in a **stratigraphy_layers_for_qgis2threejs** group, coloured from the plugin's stratigraphy colour scheme. These layers are what the third-party Qgis2threejs plugin needs to draw a 3D borehole visualisation. Running the tool again drops and recreates the views and the group.

**Steps**

1. **Midvatten ▸ Utilities ▸ Prepare 3D-data for Qgis2threejs plugin**.
2. The **stratigraphy_layers_for_qgis2threejs** group appears with the `strat_obs_p_for_qgsi2threejs` layer and one `strat_*` layer per stratigraphy type.
3. In the Qgis2threejs plugin, add `strat_obs_p_for_qgsi2threejs` as a point layer, and each `strat_*` layer as a polygon/line layer, and add one or more DEM layers for the terrain.
4. Run Qgis2threejs to render the 3D view.

**Options**

None — this action takes no dialog.

**Notes and messages.** If a stratigraphy type's colour cannot be resolved, the plugin logs *"Setting color from dict failed"* for that layer and leaves it uncoloured.

**Data written.** Database views (one per stratigraphy type, and the obs-points view) — no table data is changed.

---

### Calculate database table row
*Menu:* Midvatten ▸ Utilities ▸ Calculate database table row · *Toolbar:* no · *Requires:* a database selected in Settings

**What it does.** Counts the rows in every table of the active database and writes a table of `Tablename` / `Nr of rows` to the QGIS log message panel.

**Steps**

1. **Midvatten ▸ Utilities ▸ Calculate database table row**.
2. Open the QGIS **Log Messages Panel** (bottom of the window) to read the row counts.

**Options**

None — this action takes no dialog.

**Notes and messages.** Confirms with *"Calculation done, see log for results."* If counting fails for one or more tables, it warns and logs *"Sql failed:\n%s\n"* with the failing statements.

**Data written.** None.

---

### List of values from selected features
*Menu:* Midvatten ▸ Utilities ▸ List of values from selected features · *Toolbar:* yes · *Requires:* nothing — works without a database selected; needs a vector layer active in the Layers panel

**What it does.** Reads one column from the features currently selected in the active QGIS layer and turns the values into a SQL `IN (...)` filter string — handy for lifting a set of obsids (or any other column's values) out of a map selection for reuse elsewhere, such as pasting into [Custom plots](Plots#custom-plots) or [Custom drill report](Reports#custom-drill-report).

**Steps**

1. Select the features you want in the map, with the target layer active.
2. **Midvatten ▸ Utilities ▸ List of values from selected features**. The **Values from selected features** dialog opens, its **Select column** combo already filled from the active layer's fields (defaulting to `obsid` if present).

   ![List of values from selected features dialog](images/2.0.0/utils_list_of_values.png)
3. Pick the column in the combo, or click **Reload columns** if you changed the active layer after opening the dialog.
4. Check **Sorted unique list** to deduplicate and sort the values instead of listing them in feature order.
5. Check **Apply filter on selected layer** to also set the resulting string as the layer's subset filter.
6. Check **Copy to clipboard** to copy the filter string.
7. Click **Ok**.

**Options**

| Control | Meaning | Default |
|---|---|---|
| **Select column** | Column to read from the active layer's selected features | `obsid` if present |
| **Reload columns** | Re-reads the field list from the currently active layer | — |
| **Sorted unique list** | Remove duplicates and sort the list; unchecked prints all values in feature order | checked |
| **Apply filter on selected layer** | The selected layer is filtered automatically using the resulting string | unchecked |
| **Copy to clipboard** | Copy the resulting filter string to the clipboard | unchecked |

**Notes and messages.** If the active layer changed since the dialog opened, it reloads the column list and warns *"Column list reloaded. Select column and press Ok."* instead of running. With no selection, it reports *"No features selected!"* On success it confirms *"List of %s selected %s written to log"* (count and column name) and writes the filter string to the log; if the subset filter failed to apply, the message is prefixed *"Filtering failed! "*.

**Data written.** None in the database; may set the active layer's QGIS subset filter and the system clipboard.

---

### Add obs_points/obs_lines view
*Menu:* Midvatten ▸ Utilities ▸ Add obs_points/obs_lines view · *Toolbar:* no · *Requires:* a database selected in Settings

**What it does.** SpatiaLite only. Creates two editable SpatiaLite views, `view_obs_points` and `view_obs_lines`, that stand in for the `obs_points` and `obs_lines` tables. QGIS's SpatiaLite provider needs a `rowid`-like column to edit a layer reliably, and a plain table's `ROWID` does not always satisfy it; these views expose a `rowid` column and work like the underlying tables in every other way.

**Steps**

1. **Midvatten ▸ Utilities ▸ Add obs_points/obs_lines view**.
2. Reload the layers, for example with [Load default db-layers to qgis](Database-management#load-default-db-layers-to-qgis), so QGIS picks up the views.

**Options**

None — this action takes no dialog.

**Notes and messages.** Run against a PostgreSQL/PostGIS database, this is a no-op — PostGIS is not affected by the issue — and reports *"Views not added for PostGIS databases (not needed)!"* On SpatiaLite it confirms with a message that starts *"Views added. Please reload layers"* and points at [Load default db-layers to qgis](Database-management#load-default-db-layers-to-qgis).

**Data written.** SpatiaLite views `view_obs_points`, `view_obs_lines` (dropped and recreated if they already exist); their registration in `views_geometry_columns`.

---

### Reset settings
*Menu:* Midvatten ▸ Utilities ▸ Reset settings · *Toolbar:* no · *Requires:* nothing

**What it does.** Clears the plugin's in-memory Settings-dock state — the selected database connection and every other choice held in the Settings dock — back to an empty default, and saves that empty state into the current QGIS project. Use it to start over with a clean Settings dock, for example after switching to a project that should not inherit the previous project's database selection.

**Steps**

1. **Midvatten ▸ Utilities ▸ Reset settings**.
2. If the Settings dock is open, it clears and reactivates so you can pick a database again.

**Options**

None — this action takes no dialog.

**Notes and messages.** None; the dock's fields simply go blank.

**Data written.** None in the database; overwrites the plugin's own settings stored in the QGIS project file.

---

### About
*Menu:* Midvatten ▸ About (top-level plugin menu, not under Utilities) · *Toolbar:* no · *Requires:* nothing

**What it does.** Opens an **About Midvatten plugin for QGIS** window showing the installed plugin version, author and homepage, read from the plugin's own `metadata.txt`.

**Steps**

1. **Midvatten ▸ About**.

**Options**

None — this action takes no dialog beyond the About window itself.

**Notes and messages.** None.

**Data written.** None; writes a temporary HTML file used only to render the About window.
