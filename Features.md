# Features — Midvatten plugin v2.0

> **Figure needed** — `images/features_overview_v2.png`
> _A composite screenshot showing several Midvatten features side by side: the QGIS map canvas with observation points, a time series plot, a section plot with well screens, and a piper diagram. Should give a visual overview of what the plugin can do._

![Feature overview](images/features_overview_v2.png)

---

## Database management

- **Create SpatiaLite database** — generates a new empty SpatiaLite database with the full predefined Midvatten schema.
- **Populate PostGIS database** — sets up a PostgreSQL/PostGIS database with the Midvatten schema, with support for configurable database schema (v2.0).
- **Load default layers** — loads all database layers into QGIS with predefined symbology, custom edit forms, and edit form logic.
- **Upgrade database** — upgrades databases from older plugin versions to the current schema (required when upgrading from v1.x).

---

## Import tools

### General CSV import
Imports CSV files or QGIS vector layers into any database table. Supports:
- Observation points and observation lines
- Water level data (manual measurements and logger time series)
- Water flow readings
- Water quality data (laboratory and field)
- Stratigraphy data
- VLF and seismic data
- Meteorological observations

### Logger import (DiverOffice / Levelogger / HOBO) — v2.0
A single unified import dialog for logger files from:
- **Diver-Office** (van Essen Instruments) — including barometric pressure files (imported to `meteo` table)
- **Levelogger** (Solinst)
- **HOBO** (Onset)

Instrument serial numbers are automatically extracted and stored in `w_logger_series`.

### Interlab4 import
Imports laboratory water quality data in Interlab4 format. v2.0 additions:
- **Destination toggle** — import to `w_qual_lab` or `s_qual_lab`
- **Bulk obsid assignment** — search, fill, skip, and sort observation IDs before import

### FieldLogger / FieldForm import
Imports field data from the FieldLogger and FieldForm Android/iOS apps.

---

## Export tools

- **Export to CSV files** — exports selected database tables for selected features to a set of CSV files.
- **Export to SpatiaLite database** — exports all data for selected features to a new SpatiaLite database. In v2.0, includes a progress dialog and automatic migration of logger metadata to `w_logger_series`.
- **Export to FieldLogger format** — creates input files with observation point locations and parameter definitions for the FieldLogger/FieldForm apps.

---

## Edit and calculate

- **Calculate w level from manual measurements** — derives water level (m above sea level) from manual depth-to-water measurements and ground surface elevation.
- **Edit water level logger data (LoggerEditor)** — interactive editor for time series from water level loggers. v2.0 features:
  - Reference subplot panel showing reference series alongside logger data
  - Multicursor crosshair across all visible subplots
  - Reference series filter: one series per cartesian-product combination of selected filter values
  - Calibration and normalization tools
  - Trend adjustment
- **Calculate Aveflow from Accvol** — derives average flow from accumulated volume readings.

---

## Visualisation — plots

### Time Series Plot
Click on observation points to plot time series of any stored parameter (water levels, pH, flow rates, etc.) in a separate interactive window.

### XY Scatter Plot
Click on seismic or VLF profiles to plot interpreted results as XY scatter plots.

### Stratigraphy Plot
Click on observation wells to display stratigraphy log plots.

### Section Plot
Select a set of observation points and a profile line to generate a cross-section showing:
- Stratigraphy (geology bars with configurable colours and hatch patterns)
- Water levels (point and line plots for selected dates)
- Bedrock and ground surface from DEM raster layers
- **Well screens** (v2.0) — configurable overlay style driven by `zz_screen_plots`
- **TEM data** (v2.0) — colour-mapped resistivity cross-sections from `tem_data`, with colormap, normalisation (log/linear), and shading (nearest/gouraud) controls
- **Profile images** (v2.0) — background geophysical images from `profile_images`, positioned by map extent with optional pixel crop and transparency
- Seismic data (ground and bedrock values from `seismic_data`)
- **Reverse x-axis button** (v2.0)
- **Detach figure button** (v2.0) — float the plot in a standalone window
- Right-click on the plot flashes the corresponding position on the section line in QGIS

### Piper Diagram
Create Piper diagrams (water chemistry trilinear diagrams) from selected observation points.

### Custom Plots
User-defined time series or scatter plots using matplotlib templates. v2.0 includes a style-fix dialog to repair templates across matplotlib versions.

---

## Visualisation — reports

- **General drill report** — click an observation point to get a borehole log report with stratigraphy and water level statistics.
- **Custom drill report** — like the general report but with a configurable layout.
- **Water quality report** — tabular HTML report of water quality data for selected observation points.
- **Compact water quality report** — condensed version of the water quality report.

---

## Utilities

- **Load stratigraphy symbology** — loads predefined stratigraphy symbology into QGIS.
- **Prepare 3D data for QGIS2threejs** — prepares layers for 3D borehole visualization using the QGIS2threejs plugin.
- **Load data domain tables to QGIS** — loads reference/lookup tables into QGIS as layers.
- **Load default db-layers to QGIS** — convenience shortcut for loading all default layers.
- **Calculate database table row counts** — reports row counts for all tables in the current database.
- **Calculate statistics** — descriptive statistics for selected observation IDs.
- **List of values from selected features** — extracts and lists column values from currently selected QGIS features.
