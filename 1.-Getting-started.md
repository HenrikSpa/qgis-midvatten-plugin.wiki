# 1. Getting started

This page covers the initial steps to set up a Midvatten project: creating a database, configuring the plugin settings, loading default layers, and adding your first observation points.

---

## Create a new and empty database

### SpatiaLite (SQLite) database

1. Select **Midvatten → Database Management → Create a new empty Midvatten DB**
2. In the dialog, select your desired coordinate reference system (CRS) and locale
3. Set the file path and name for the new `.sqlite` database file
4. Click **OK** — a new database is created with the full predefined Midvatten schema

> **Figure needed** — `images/create_new_db_dialog.png`
> _Show the "Create new Midvatten DB" dialog with the CRS selector, locale dropdown, and file path field visible._

### PostgreSQL / PostGIS database

1. Select **Midvatten → Database Management → Populate a PostGIS database to a new Midvatten project DB**
2. Connect to your PostgreSQL server
3. Optionally specify a **database schema** (useful when sharing a PostgreSQL server across multiple projects)
4. Click **OK** to populate the database with the Midvatten schema

> **Figure needed** — `images/create_postgis_dialog.png`
> _Show the PostGIS population dialog with the connection settings and optional schema field._

---

## Midvatten settings

Open the Midvatten settings panel using any of:
- **Midvatten → Midvatten Settings**
- Keyboard shortcut **F6**
- The Midvatten Settings button in the toolbar

> **Figure needed** — `images/settingsdockdialog_v2.png`
> _Show the Midvatten Settings dock panel with the database path field and the tab bar showing TSplot, XYplot, WQual report, Piper tabs. The database should be set to a real path._

The settings panel has the following tabs:

| Tab | Purpose |
|---|---|
| Main | Select the active database (SQLite file path or PostGIS connection) |
| TSplot | Settings for time series plots |
| XYplot | Settings for XY scatter plots |
| WQual report | Settings for water quality reports |
| Piper | Settings for Piper diagrams |

---

## Load default layers

After selecting a database in settings, load all default layers with predefined symbology and custom edit forms:

1. Confirm the correct database is selected in Midvatten Settings
2. Select **Midvatten → Load default db-layers to QGIS**
3. The following layer group is added to the QGIS layer panel:

> **Figure needed** — `images/layers_panel_v2.png`
> _Show the QGIS layer panel with the Midvatten layer group expanded, listing the default layers (obs_points, obs_lines, w_levels, stratigraphy, screen, etc.)._

The default layers include:
- **obs_points** / **obs_lines** — observation points and survey lines
- **w_levels** — manual water level measurements
- **w_levels_logger** — logger time series
- **w_logger_series** — logger series metadata
- **screen** — well screen data
- **stratigraphy** — geological stratigraphy
- **w_qual_lab** / **w_qual_field** — water quality data
- Spatial views: **obs_p_w_lvl**, **obs_p_w_strat** (observation points with related data indicated)

If your QGIS project CRS matches the database CRS, the map automatically zooms to the extent of the `obs_points` layer.

---

## Add observation points and lines

1. Select the **obs_points** (or **obs_lines**) layer in the layer panel
2. Click the edit (pencil) button to start editing
3. Digitize a point or line on the map
4. Fill in the attribute form that appears — at minimum, enter a unique **obsid**

> **Figure needed** — `images/obs_points_form_v2.png`
> _Show the obs_points attribute form (or the dual-view attribute table) with the obsid, name, and other fields visible._

5. Stop editing and save

**On choosing obsids**: The obsid is the primary key that links all data tables (`w_levels`, `stratigraphy`, `w_qual_lab`, etc.) to an observation point. Choose an obsid that will remain stable throughout the project's lifetime — renaming it later requires updating all related tables.

---

## Add isolated observations manually

To add data directly to a table without using an import tool:

1. Open the attribute table for the target table (e.g., **w_levels** for manual water level readings, **stratigraphy** for geology data)
2. Click the edit (pencil) button to start editing
3. Click **Add feature** to insert a new row
4. Fill in the form or inline row

> **Figure needed** — `images/w_qual_forms_dual_view.png`
> _Show the dual-view attribute table for w_qual_lab or w_qual_field with the form side visible, showing obsid, parameter, value, and unit fields._

5. Save and stop editing

Tables available for manual entry:
- `w_levels` — water level measurements
- `w_flow` — water flow readings
- `stratigraphy` — stratigraphy/geology log
- `w_qual_lab` — laboratory water quality data
- `w_qual_field` — field water quality measurements
- `screen` — well screen intervals

---

## Reset settings

If you move a database file or experience plugin errors related to database paths, reset the plugin settings:

**Midvatten → Utilities → Reset settings**

This clears the stored database path and table/column metadata from the QGIS project file.

---

## Function key shortcuts

**F6** opens the Midvatten Settings dock. No other shortcuts are registered.
