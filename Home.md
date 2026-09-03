Midvatten turns QGIS into an interface for editing and viewing hydrogeological observational data — drillings, water levels, seismic data and more. Data lives in a spatially enabled SQLite database (SpatiaLite) or in a PostgreSQL database with the PostGIS extension. Midvatten 2.0.0 requires QGIS ≥ 3.40, including QGIS 4.x, and runs on both Qt5 and Qt6 builds.

Installed, the plugin adds a Midvatten menu and toolbar to the QGIS main window:

![Some of the features: map, time series, Piper, section, stratigraphy, logger editor, reports](images/2.0.0/home_feature_collage.png)

![QGIS with the Midvatten menu and toolbar](images/2.0.0/home_main_window.png)

Every feature is reached from that menu, grouped into one submenu per task:

![The Midvatten menu](images/2.0.0/home_midvatten_menu.png)

Start with [[Installation]], then [[Getting-started]], which builds a project from scratch around the small fictional site of the [[tutorial dataset|tutorial_data/README]] shown below. The how-to pages listed further down cover each part of the menu in detail.

![Tutorial site](images/2.0.0/home_tutorial_map.png)

> **First start:** Midvatten needs three Python packages (numpy, pandas, matplotlib). The qpip helper plugin installs them for you on first start — see [Python packages and the qpip helper](Installation#python-packages-and-the-qpip-helper).

## Features by menu

| Submenu | Actions |
|---|---|
| [[Import-data]] | Import data using general csv format · Import logger data (DiverOffice / Levelogger / Hobo) · Import w quality from lab data using interlab4 format · Import data using FieldLogger format |
| [[Export-data]] | Export to a set of csv files · Export to another spatialite database · Export to FieldLogger or FieldForm format |
| [[Edit-data]] | Calculate w level from manual measurements · Edit water level logger data · Calculate Aveflow from Accvol |
| [[Plots]] | Time series plot · Scatter plot · Stratigraphy plot · Section plot · Custom plots · Piper diagram |
| [[Reports]] | General drill report · Custom drill report · Water quality table · Compact water quality reports |
| [[Database-management]] | Create a new Midvatten project database · Make selected PostgreSQL database into a Midvatten project database · Vacuum the database · Backup the database · Load default db-layers to qgis · Fix 100-row attribute-table cap (refresh SpatiaLite layer statistics) |
| [[Utilities]] | Load data domain tables to qgis · Load data tables to qgis · Load stratigraphy symbology to qgis · Prepare 3D-data for Qgis2threejs plugin · Calculate database table row · List of values from selected features · Add obs_points/obs_lines view |

## What's new in 2.0.0

- Runs on both Qt5 and Qt6 builds of QGIS, including QGIS 4.x.
- New `w_logger_series` table: logger series metadata (source, instrument/serial, description, comment) now lives separately from `w_levels_logger` readings.
- New `screen` table (with `diam_inner`/`diam_outer`) and `zz_screen_plots` style table, plus `tem_data` and `profile_images`.
- `ON DELETE`/`UPDATE CASCADE` on obsid foreign keys, and unique indexes preventing duplicate readings per obsid and timestamp.
- PostgreSQL/PostGIS now supports configurable database schemas.
- A single, unified logger import dialog for DiverOffice, Levelogger and HOBO files.
- LoggerEditor gained a duplicate-timestamp resolution workflow and a Series tab for `w_logger_series` metadata.
- CSV import, import security and error reporting were hardened throughout.

| QGIS | Plugin |
|---|---|
| ≥ 3.40, including 4.x (Qt5 or Qt6) | **2.0.0** (this wiki) |
| ≥ 3.34 | 1.8.1 |
| ≥ 3.22 | 1.7.0 |
| ≥ 3.16 | 1.6.10 |
| ≥ 3.4.5 | ≤ 1.6.9 |

> **Coming from Midvatten 1.x?** Your database needs a one-time migration before 2.0.0 can use it: see [[Upgrading a 1.x database|Upgrading-a-1.x-database]].

## Get help

Ask on [GIS StackExchange](http://gis.stackexchange.com/search?q=midvatten), or report a bug with screenshots and a description on the [issue tracker](https://github.com/henrikspa/qgis-midvatten-plugin/issues?state=open). Also see the [[FAQ]].

## Licence

Midvatten is released under the [GNU GPL v2](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html) license.

## Users on older versions

If you run Midvatten 1.x or earlier, see [[Legacy-documentation]] for the archived wiki pages.
