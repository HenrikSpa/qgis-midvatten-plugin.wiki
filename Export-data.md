Midvatten has three exporters, all under **Midvatten ▸ Export data from database**. Two of them read the database described in [[Database-tables]] and need a database selected in the [[Settings]] dock; the third writes a location file for a field app and can work from any point layer.

Pick the exporter by what you want to end up with:

| You want | Use |
|---|---|
| One `.csv` file per table, for a spreadsheet or another program | [Export to a set of csv files](#export-to-a-set-of-csv-files) |
| A new, self-contained Midvatten database with a subset of your data — or a copy of a Midvatten 1.x database on the current schema | [Export to another spatialite database](#export-to-another-spatialite-database) |
| A location file for the FieldLogger or FieldForm app | [Export to FieldLogger or FieldForm format](#export-to-fieldlogger-or-fieldform-format) |

**Selection decides the scope.** The first two exporters read the features selected in `obs_points` and `obs_lines` at the moment you pick the menu entry. With a selection, only those observation points and lines — and the observations belonging to them — are exported. With nothing selected, everything is exported. Data domain tables (the `zz_*` tables) are always exported in full, because the exported data would otherwise reference values that are not there.

Every example below uses the [[tutorial dataset|tutorial_data/README]].

---

### Export to a set of csv files
*Menu:* Midvatten ▸ Export data from database ▸ Export to a set of csv files · *Toolbar:* no · *Requires:* a database selected in Settings, and `obs_points`, `obs_lines` not in edit mode if they are loaded

**What it does.** Writes one `<table>.csv` file per database table into a folder you choose. Each file starts with a header row of the column names, values are separated by `;`, and the files are UTF-8 encoded — the same layout the general CSV importer reads, so an export followed by an import round-trips.

**Steps**

1. Select the observation points you want in the `obs_points` layer — for example `OW100`, `PW1001` and `Pz0917` — and any lines in `obs_lines`. Select nothing to export the whole database.
2. **Midvatten ▸ Export data from database ▸ Export to a set of csv files**. The **Export to CSV** dialog opens.

   ![Export to CSV dialog](images/2.0.0/export_csv_dialog.png)
3. Click **Browse…** and pick the destination folder. The **Export folder:** field is read-only and shows *"Select export folder…"* until you have chosen one; **OK** stays disabled until then.
4. Leave **Convert rich-text (HTML) fields to plain text** checked unless you want the raw HTML.
5. Click **OK**. Each written file is confirmed in the QGIS message bar with *"Data written to file %s."*

**Options**

| Control | Meaning | Default |
|---|---|---|
| **Export folder:** | The destination folder. Read-only — set it with **Browse…** | empty (*"Select export folder…"*) |
| **Browse…** | Opens a folder picker (directories only) and enables **OK** | — |
| **Convert rich-text (HTML) fields to plain text** | Strip HTML markup from the `com_html` column so the text stays on one cell instead of breaking rows in Excel or LibreOffice | checked |
| **OK** | Run the export. Disabled until a folder is chosen | disabled |
| **Cancel** | Close without exporting | — |

**Notes and messages.**

- **What ends up in the folder.** One file per table that has rows to export: the data domains `zz_flowtype`, `zz_meteoparam`, `zz_screen_plots`, `zz_staff`, `zz_strat`, `zz_stratigraphy_plots`, `zz_capacity`, `zz_capacity_plots` (always complete); the observation-point tables `obs_points`, `comments`, `w_levels`, `w_logger_series`, `w_levels_logger`, `w_flow`, `w_qual_lab`, `s_qual_lab`, `w_qual_field`, `screen`, `stratigraphy`, `meteo`; the observation-line tables `obs_lines`, `vlf_data`, `seismic_data`, `tem_data`, `profile_images`; the extra data tables `w_qual_logger` and `spatial_history`; and `zz_interlab4_obsid_assignment`. A table that holds no rows for your selection is skipped, and a table that does not exist in the database is skipped with *"Table %s didn't exist. Skipping it."*
- **Geometries travel as WKT.** A geometry column is written with `ST_AsText`, so `obs_points.geometry` becomes `POINT (…)` and `obs_lines.geometry` becomes `LINESTRING (…)`. The coordinate columns `east` and `north` are exported as they stand, alongside the geometry.
- Existing files with the same names in the destination folder are overwritten without asking.
- The HTML conversion only touches `com_html`; every other text column is exported byte for byte.

> **Changed in 2.0.0:** the export used to start straight from a folder picker. It now has a dialog, and the new **Convert rich-text (HTML) fields to plain text** option — on by default — fixes the broken rows that a rich-text comment used to produce when the CSV was opened in a spreadsheet.

**Data written.** Nothing is written to the database; the export only reads it. The result is one `.csv` file per table in the folder you chose (see [[Database-tables]] for what each file contains).

---

### Export to another spatialite database
*Menu:* Midvatten ▸ Export data from database ▸ Export to another spatialite database · *Toolbar:* no · *Requires:* a database selected in Settings, and no Midvatten table loaded in QGIS in edit mode

**What it does.** Creates a brand new SpatiaLite database on the current Midvatten schema and copies your data into it. Because the destination is always created fresh, this is two things at once: a way to hand a colleague a self-contained database holding only the observation points they need, and the supported route for moving a Midvatten 1.x SpatiaLite database onto the 2.0.0 schema — the old `w_levels_logger.source` column is turned into `w_logger_series` rows on the way (see below). PostgreSQL/PostGIS databases are migrated with SQL instead; the plugin does not automate that.

**Steps**

1. Select the observation points and lines you want, or select nothing to copy everything.
2. **Midvatten ▸ Export data from database ▸ Export to another spatialite database**. If the source database contains rows sharing an obsid and a timestamp, a *Duplicate timestamps detected* question appears first, lists the affected tables with counts, explains that the exported database keeps only the earliest duplicate row per timestamp, and asks *"Continue with export?"* Answer **No** and clean the duplicates up first — [[Edit-data]] has a duplicate resolver for logger data.
3. The dialog opens, titled **Export to SpatiaLite database (selected)** when something is selected and **Export to SpatiaLite database (all)** when nothing is. **EPSG code:** is pre-filled with the SRID of the source `obs_points` table, and the two timezone fields with the time zones recorded in the source database.

   ![Export to SpatiaLite database dialog](images/2.0.0/export_spatialite_dialog.png)
4. Set **Database path:** with **Browse…** — the file must not exist yet — and click **OK**.
5. A first progress dialog says *"Creating new database, please wait..."* while the empty database is built; it has no Cancel button. The copy then runs in a second progress dialog, *"Exporting data, please wait..."*, whose label becomes *"Exporting: "* plus the table name as each table starts, and whose bar counts the rows written.

   ![SpatiaLite export progress dialog](images/2.0.0/export_spatialite_progress.png)
6. When it finishes you get *"Export done, see differences in log message panel"*. The log holds a table of row counts headed *"Tables with different number of rows:"* — comparing source and export tells you at a glance what your selection left out.

**Options**

| Control | Meaning | Default |
|---|---|---|
| **Locale:** | Recorded in the new database's `about_db`. Only `sv_SE` has a special meaning — it gives the Swedish attribute forms, drill reports and stratigraphy symbology; every other value gives the English ones. Choosing a locale also resets the three fields below to that locale's defaults | your system locale, else `en_US` |
| **EPSG code:** | Coordinate system of the new database. Change it to reproject the geometries on the way out | the source `obs_points` SRID |
| **Logger timezone (w_levels_logger):** | The fixed UTC offset that `w_levels_logger.date_time` values are stored in. Recorded in the new database's `about_db` | the source database's value |
| **Levels timezone (w_levels):** | The named time zone (for example `Europe/Stockholm`) that `w_levels.date_time` values are stored in | the source database's value |
| **Database path:** + **Browse…** | Where to write the new `.sqlite` file | empty |
| **OK** / **Cancel** | Start the export, or close without exporting | — |
| **Cancel** (progress dialog) | Stop the running copy. The half-written database file is deleted, and the message bar reports *"Export cancelled."* | — |

**Notes and messages.**

- **`source` becomes `w_logger_series`.** When the source database still has the old `w_levels_logger.source` column and the new database has `w_logger_series` and `w_levels_logger.series_id`, the copy creates one series row per distinct combination of `obsid` and `source`, with `description` set to `Upgraded from Midv 1.x`, and points every copied reading at its series through `series_id`. `created_at` gets the database default, so it records the export time — the original import time cannot be recovered. Afterwards, point the [[Settings]] dock at the new `.sqlite` file and archive the old one.
- **The copy runs off the GUI thread**, so QGIS stays responsive and **Cancel** takes effect between chunks of 5 000 rows.
- Rows that clash with a unique index or a foreign key in the destination are skipped and counted in the log — the row-count table at the end is where you see them.
- Leaving **Database path:** empty stops the export with *"No destination path specified."*, and pointing it at a file that already exists stops it with *"A database with the chosen name already existed. Cancelling..."* — the destination is always created from scratch, never written into. If the new database cannot be created you get *"Export to spatialite failed, see log message panel"*, and a failure during the copy gives *"Export failed, see log message panel"* or *"Export failed unexpectedly."*
- The new database keeps only the spatial reference systems it needs, and is vacuumed at the end, so the file is as small as it can be.

> **Changed in 2.0.0:** the export runs in a worker thread with a real progress dialog and a working **Cancel** that removes the partial file; the source database is checked for duplicate timestamps before anything is written; and the `w_levels_logger.source` column is migrated into the new `w_logger_series` table instead of being dropped.

**Data written.** A new SpatiaLite file containing every table of [[Database-tables]] that had rows to copy, plus `w_logger_series.obsid`, `.source`, `.description` and `w_levels_logger.series_id` when a 1.x database is migrated. The source database is not modified.

---

### Export to FieldLogger or FieldForm format
*Menu:* Midvatten ▸ Export data from database ▸ Export to FieldLogger or FieldForm format · *Toolbar:* no · *Requires:* nothing — with no database selected you can still export locations from a loaded point layer

**What it does.** Writes the location file that the FieldLogger or FieldForm app reads: which places to show on the app's map, and which input fields to offer at each place. You build the input fields once, group them by sub-location, paste in the obsids, and export. What you record in the app comes back with **Import data using FieldLogger format** — see [[Import-data]].

Each location in the app is named `obsid.<Location suffix>`, and each sub-location under it `obsid.<Location suffix>.<Sub-location suffix>`; empty suffixes are left out. Parameters sharing a sub-location are shown together in the app, which is why the default settings put water levels, comments and water quality in separate groups.

**Steps**

1. **Midvatten ▸ Export data from database ▸ Export to FieldLogger or FieldForm format**. The **Export to Fieldlogger dialog** window opens with the left panel of buttons and one input field group.

   ![Export to FieldLogger dialog](images/2.0.0/export_fieldlogger_dialog.png)
2. Choose the **Export format**: **FieldLogger** (a `;`-separated `.csv`) or **FieldForm** (a `.json`).
3. Click **Default settings** to fill the dialog with a ready-made set of input fields and three groups (`level`, `comment`, `quality`), or build your own with **Create Input Fields**.
4. In the **Create Input Fields** dialog, either type a **name** directly or pick a **parameter** and a **unit** by browsing a **table** and **column** of the database — the two are joined into `parameter.unit`. Set the **type**, and a **hint** for the field worker. Click **Add input field**; the field appears in the list to the right. Copy the lines you want from that list and paste them into an **Input fields** box in the main window.
5. Under **Locations from:**, choose **table obs_points (id obsid)** or **point layer:** plus its **id column:**. Select the observation points you want in that layer and click **Paste selected ids** in the group's **Locations** box.
6. Give the group a **Sub-location suffix** (and a **Location suffix** if you need one, for example a project number). Click **More Fields and Locations** for another group.
7. Click **Preview** to read the file before writing it, then **Export** and choose a file name. For FieldForm the proposed name is `locations_<today>.json`.

**Options**

Main window:

| Control | Meaning | Default |
|---|---|---|
| **Export format**: **FieldLogger** / **FieldForm** | FieldLogger writes a `;`-separated `.csv`; FieldForm writes a `.json` location file. Switching also switches the input **type** list of the **Create Input Fields** dialog | `FieldLogger` (or your last saved choice) |
| **Create Input Fields** | Opens the input-field builder described below | — |
| **More Fields and Locations** | Adds another empty input field group (its own sub-location, input fields and locations) | one group |
| **Locations from:** **table obs_points (id obsid)** / **point layer:** | Where **Paste selected ids** takes obsids from. The layer combo lists point layers only, and **id column:** picks the field holding the id | `table obs_points (id obsid)`, or the layer option when no database is available |
| **Save settings** | Store the current input fields and groups, so the next export starts from them. Settings are also stored automatically when you press **Export** | — |
| **Clear settings** | Forget the stored input field groups and go back to the FieldLogger format. Confirmed with *"Settings cleared."* Press **Save settings** to put your current dialog back | — |
| **Settings strings** | Show the stored settings as editable text, one dialog for the **Create Input Fields** list and one for the groups. Copy them into another QGIS project's dialog to move a whole configuration across | — |
| **Default settings** | Replace both with the built-in defaults for the chosen format. Confirmed with *"Settings updated."* | — |
| **Preview** | Show the file that would be written, in a resizable read-only window | — |
| **Export** | Write the file. You are asked for a file name (*"Choose a file name"*) | — |
| **Sub-location suffix** | Per group: the last part of the sub-location name — for example `level`, `quality`, `comment` | empty |
| **Input fields** | Per group: the input field lines for that sub-location, in the order the app shows them. The topmost is the one selected first in the app | empty |
| **Locations** + **Paste selected ids** | Per group: the obsids this group applies to. **Paste selected ids** appends the selection from the layer chosen under **Locations from:** | empty |
| **Location suffix (ex. project number)** | Per group: appended to every obsid, to separate locations that share an obsid | empty |

**Create Input Fields** dialog:

| Control | Meaning | Default |
|---|---|---|
| **Browse for parameter in database**: **table** / **column** / **parameter** | Pick a table and column, then one of its distinct values, to use as the parameter part of the name | empty |
| **Browse for unit in database**: **table** / **column** / **unit** | The same, for the unit part | empty |
| **name** | The input field name. Filled automatically as `parameter.unit` when both browsers have a value; you can also type it | empty |
| **type** | FieldLogger: `numberDecimal\|numberSigned` (decimals with a sign) or `text` — it decides the app's keyboard. FieldForm: `number`, `text`, `choice`, `multichoice`, `photo`, `check`, `date`, `time`, `datetime` | empty |
| **hint** | The help text shown to the field worker, for example `depth to water` | empty |
| **options (FieldForm)** | FieldForm only, and only for `choice` and `multichoice`: the values to choose between, as a comma-separated JSON list such as `"OptionA", "OptionB"` | empty, disabled for FieldLogger |
| **default value (FieldForm)** | FieldForm only: the value a `choice` field starts on | empty, disabled for FieldLogger |
| **Add input field** | Add the field to the list on the right, from where you copy it into a group | — |

**Notes and messages.**

- **Settings persist only when you save them.** **Save settings** and **Export** both store the current configuration in the QGIS project; closing the window any other way discards your edits.
- **Coordinates are converted to WGS84 for you.** FieldLogger and FieldForm want latitude/longitude, so the export transforms every location to EPSG:4326 itself — from the database CRS when **Locations from** is `table obs_points`, or from the layer CRS when it is a point layer. Your database can stay in its projected CRS (for example EPSG:3006). The export only stops when the converted values fall outside ±90 / ±180, which means the source CRS is wrong or undefined: *"Coordinates for %s are not WGS84 latitude/longitude (got e.g. %s). Check the CRS of the layer or the obs_points geometry."* A layer without a CRS is refused with *"Layer %s has no valid CRS, so its coordinates cannot be converted to latitude/longitude. Set the layer CRS first."* An obsid with no coordinates at all is left out of the file and reported as *"Critical: Obsid %s did not have lat-lon coordinates. Check obs_points table"*.
- A group with no input fields is skipped with *"Warning: Empty input fields list for group nr %s"*. The same field name in two groups is exported once, with the last definition winning and *"The parameter %s exists more than once and the last one will overwrite the previous."* in the log.
- **Create Input Fields** refuses an empty **name** (*"Error, input name not set"*), an empty **type** (*"Error, input type not set"*) and a name already in the list (*"Error, input name already existing. No duplicates allowed"*). A FieldLogger field must have a hint, so an empty one becomes a single space and you are told: *"Warning, hint not given and will be set to a space (\" \") as it must exist"*.
- **Keep the FieldForm file name pattern.** FieldForm's FTP sync only downloads files named `locations*.json` and imports each file name once, so use a new name for every export — the proposed `locations_<today>.json` does that for you.
- If the file cannot be written you get *"Writing of file failed!: %s "*.

> **Changed in 2.0.0:** FieldForm is supported alongside FieldLogger, with its own input types and the `options` and `default value` fields; **Default settings**, **Clear settings** and **Settings strings** now rebuild the open window instead of requiring a restart; and the preview opens in a resizable, scrollable window.

**Data written.** Nothing is written to the database. The result is one `.csv` (FieldLogger) or `.json` (FieldForm) location file, plus the input field settings stored in the QGIS project when you press **Save settings** or **Export**.
