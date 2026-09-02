This tutorial builds a small Midvatten project from scratch using the [[tutorial dataset|tutorial_data/README]] — download the zip linked there and unpack it somewhere convenient before starting. Each part below ends with what you should see; if something looks different, back up and re-check the previous step.

![The Midvatten menu](images/1.9.0/home_midvatten_menu.png)

## 1. Install and open the Settings dock

Install the plugin as described in [[Installation]] (on first start, a `qpip` dialog offers to install the required Python packages — see [Python packages and the qpip helper](Installation#python-packages-and-the-qpip-helper)). Once installed, the **Midvatten** menu and toolbar shown above appear in QGIS.

Open the Midvatten Settings dock with **F6**, or **Midvatten → Midvatten Settings**. It docks on the side of the QGIS window with a **DB** tab and tabs for **TSplot**, **XYplot**, **WQual report** and **Piper** — see [[Settings]] for every control. Leave it open; you will select a database in it in the next part.

**You should see:** the Midvatten Settings dock, database type empty, no database selected yet.

## 2. Create the tutorial database

**Midvatten → Database management → Create a new Midvatten project database**

![Create a new Midvatten project database](images/1.9.0/getting_started_new_db_dialog.png)

The dialog defaults to locale `en_US` and EPSG `4326`. For this tutorial:

1. Leave **Locale:** at `en_US`.
2. Change **EPSG code:** to `3006` (SWEREF99 TM, the CRS the tutorial dataset's coordinates are in).
3. Leave **Logger timezone (w_levels_logger):** and **Levels timezone (w_levels):** empty.
4. Set **Database path:** to `tutorial_new.sqlite` (browse to a folder you can find again).
5. Click **OK**.

**You should see:** a new, empty `tutorial_new.sqlite` file with the full Midvatten schema, and the DB tab of the Settings dock now shows **Database type: spatialite** with that path in **Select db**.

## 3. Load the default layers

**Midvatten → Database management → Load default db-layers to qgis**

![Layers panel after Load default db-layers](images/1.9.0/getting_started_layers_panel.png)

This adds a `Midvatten_OBS_DB` group to the Layers panel with the plugin's default layers and edit forms: `obs_points`, `obs_lines`, `screen`, `stratigraphy`, `w_levels`, `w_flow`, `w_qual_lab`, `w_qual_field`, `comments`, and the read-only spatial views `obs_p_w_qual_field`, `obs_p_w_qual_lab`, `obs_p_w_lvl`, `obs_p_w_lvl_logger`, `obs_p_w_strat`, `w_lvls_last_geom`. Since the database is empty so far, none of them have features yet.

`w_levels_logger` and `w_logger_series` (the raw logger-reading tables) are not part of this group — load them separately with **Midvatten → Utilities → Load data tables to qgis** once you have logger data to look at (part 6).

**You should see:** an empty `Midvatten_OBS_DB` group in the Layers panel with the layers listed above.

## 4. Import the observation points, lines, stratigraphy and water levels

Use **Midvatten → Import data to database → Import data using general csv format** four times, once per file (full reference: [[Import-data]]):

1. `csv/obs_points.csv` → table `obs_points`
2. `csv/obs_lines.csv` → table `obs_lines` (this file is semicolon-separated and has a `geometry` column holding WKT `LINESTRING` text; map it to the `geometry` column like any other column)
3. `csv/stratigraphy.csv` → table `stratigraphy`
4. `csv/w_levels.csv` → table `w_levels`

For each file: **Load data from file**, pick the CSV, map each source column to the matching database column (they share names), then run the import.

**You should see:** points appear on the map for every `obsid` in `obs_points.csv` (the map zooms to them if the project CRS matches EPSG 3006), the `vlf02` and other survey lines from `obs_lines.csv`, and populated attribute tables for `obs_points`, `obs_lines`, `stratigraphy` and `w_levels`.

## 5. Import screens and look at an observation point's form

Import `csv/screen.csv` into the `screen` table, the same way as part 4: **Midvatten → Import data to database → Import data using general csv format**.

Open the attribute form for `PW1001` (a drilled piezometer — click it on the map, or open the `obs_points` attribute table and open the form for that row).

![obs_points attribute form](images/1.9.0/getting_started_obs_points_form.png)

Switch to the **Screens** relation tab.

![Screens tab in the obs_points form](images/1.9.0/getting_started_obs_points_form_screens.png)

The Screens tab lists the well-screen intervals recorded for this piezometer, from the `screen` table (see [[Database-tables]]) — now populated by the CSV you just imported. `OW100`, a dug well, has no screen rows — only piezometers such as `PW1001` do.

**You should see:** the `obs_points` form for `PW1001` with a **Screens** tab listing one screen interval, alongside the other relation tabs.

## 6. Import logger data

**Midvatten → Import data to database → Import logger data (DiverOffice / Levelogger / Hobo)**

Import `logger/OW100_diveroffice.MON`, format **DiverOffice**, for obsid `OW100`. See [[Import-data]] for the full dialog reference.

**You should see:** new rows in `w_logger_series` (one series, obsid `OW100`) and `w_levels_logger` (its readings). If they are not visible in the Layers panel yet, load them with **Midvatten → Utilities → Load data tables to qgis**.

## 7. Calculate water level from logger data

**Midvatten → Edit data in database → Calculate w level from manual measurements**

With the `obs_points` layer active and `OW100` selected, run this tool to turn the logger series plus your manual `w_levels` readings for `OW100` into calculated water levels. Details: [[Edit-data]].

**You should see:** additional rows appear in `w_levels` for `OW100`, calculated from the logger series between your manual measurements.

## 8. First plots

Full reference for every plot type: [[Plots]].

- **Time series plot**: select `OW100` (in the map or an attribute table) and run **Midvatten → Plots → Time series plot** to see its water level series.
- **Stratigraphy plot**: select one or more points with stratigraphy data (e.g. `Pz0917`) and run **Midvatten → Plots → Stratigraphy plot**.
- **Section plot**: run **Midvatten → Plots → Section plot** along the `vlf02` line; if you have the tutorial's `dem/dem_3006.tif` loaded as a raster layer, the section plot uses it for the ground-surface profile.

**You should see:** three plot windows — a time series for `OW100`, a stratigraphy log, and a cross-section along `vlf02`.

## 9. First report

Select `Pz0917` and run **Midvatten → [[Reports]] → General drill report**. The report opens in your web browser and lists the point's stratigraphy log and water level readings, drawing on the data you imported in parts 4 and 7.

**You should see:** an HTML drill report for `Pz0917` open in your default web browser.

## 10. Where to go next

- [[Import-data]] — every import format, including w quality lab data (Interlab4) and FieldLogger.
- [[Export-data]] — get data back out as CSV, another SpatiaLite database, or FieldLogger/FieldForm.
- [[Edit-data]] — the LoggerEditor and Calculate Aveflow tools.
- [[Plots]] — scatter plots, Piper diagrams, and section plot overlays (TEM data, profile images).
- [[Reports]] — drill reports and water quality tables, in HTML.
- [[Database-management]] — PostGIS databases, backups, vacuuming.
- [[Settings]] — every setting used above, in full.

> **Using the ready-made database instead**
>
> If you would rather explore a database that already has all of the tutorial data imported (including screens, logger series, water quality and geophysics), skip parts 2–9: open `midvatten_tutorial.qgz` from the tutorial zip in QGIS, then in the Settings dock's DB tab select `tutorial.sqlite` as the database.
