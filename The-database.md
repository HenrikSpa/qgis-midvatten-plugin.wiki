# The database

The Midvatten database can be created by the plugin in two flavors:
- **SpatiaLite** — a SQLite file with spatial extension. Recommended for single-user projects.
- **PostgreSQL / PostGIS** — recommended for multi-user or server deployments. Configurable database schema (v2.0).

The database file can be opened and examined with any SQLite editor. [DB Browser for SQLite](https://sqlitebrowser.org/) or [Spatialite-gui](https://www.gaia-gis.it/fossil/spatialite_gui/index) are recommended.

---

## Entity-Relationship Diagram

```mermaid
erDiagram
    obs_points ||--o{ w_levels : "obsid"
    obs_points ||--o{ w_levels_logger : "obsid"
    obs_points ||--o{ w_logger_series : "obsid"
    w_logger_series ||--o{ w_levels_logger : "series_id"
    obs_points ||--o{ screen : "obsid"
    screen }o--o| zz_screen_plots : "screenshort"
    obs_points ||--o{ stratigraphy : "obsid"
    obs_points ||--o{ w_qual_lab : "obsid"
    obs_points ||--o{ w_qual_field : "obsid"
    obs_points ||--o{ w_flow : "obsid"
    obs_points ||--o{ meteo : "obsid"
    obs_points ||--o{ comments : "obsid"
    obs_points ||--o{ s_qual_lab : "obsid"
    obs_points ||--o{ w_qual_logger : "obsid"
    obs_points ||--o{ spatial_history : "obsid"
    obs_lines ||--o{ seismic_data : "obsid"
    obs_lines ||--o{ vlf_data : "obsid"
    obs_lines ||--o{ tem_data : "obsid"
    obs_lines ||--o{ profile_images : "obsid"
    stratigraphy }o--o| zz_strat : "geoshort"
    obs_points }o--o| zz_capacity : "capacity"
    w_flow }o--o| zz_flowtype : "flowtype"
    meteo }o--o| zz_meteoparam : "parameter"
```

---

## Tables overview

### Core observation objects

| Table | Description |
|---|---|
| **obs_points** | Observation points — the central table. All measurement tables link to this via `obsid`. |
| **obs_lines** | Observation lines (e.g. seismic profiles). |

### Water levels

| Table | Description |
|---|---|
| **w_levels** | Manual water level measurements. |
| **w_levels_logger** | Automatic water level readings from loggers (time series). |
| **w_logger_series** | Logger deployment series metadata (v2.0). Groups logger rows and stores instrument serial, source, and description. |

### Well construction

| Table | Description |
|---|---|
| **screen** | Well screen/filter intervals — depth top/bottom and screen type per obsid (v2.0). |
| **stratigraphy** | Stratigraphy (geology) layers from drillings. |

### Water quality

| Table | Description |
|---|---|
| **w_qual_lab** | Laboratory water quality analysis results. |
| **w_qual_field** | Field water quality measurements. |
| **w_qual_logger** | Water quality from logger measurements (conductivity, temp, etc.). |
| **s_qual_lab** | Soil sample laboratory analysis results. |

### Water flow

| Table | Description |
|---|---|
| **w_flow** | Water flow readings (flowtype: Momflow, Aveflow, Accvol). |

### Geophysics

| Table | Description |
|---|---|
| **seismic_data** | Interpreted data from seismic investigations (linked to obs_lines). |
| **vlf_data** | Raw VLF (Very Low Frequency) measurement data (linked to obs_lines). |
| **tem_data** | TEM2Go inversion model data per obs_line — visualised as colour-mapped cross-sections in the Section Plot (v2.0). |
| **profile_images** | Background images (e.g. geophysical cross-sections) linked to obs_lines with extent and optional pixel-crop — rendered behind section plot data (v2.0). |

### Environment

| Table | Description |
|---|---|
| **meteo** | Meteorological observations (e.g. barometric pressure from Baro-Diver loggers). |
| **comments** | Free-text comments linked to observation points. |
| **spatial_history** | Historical east/north/elevation entries for obs_points — records positional changes over time (v2.0). |

### Data domains (lookup tables)

| Table | Description |
|---|---|
| **zz_strat** | Stratigraphy class codes (geoshort) with colors and hatch patterns. |
| **zz_stratigraphy_plots** | Plot colors and symbols for stratigraphy visualization. |
| **zz_capacity** | Well capacity class codes and descriptions. |
| **zz_capacity_plots** | Colors for capacity visualization. |
| **zz_screen_plots** | Screen plot colors and hatch patterns for section plot (v2.0). |
| **zz_flowtype** | Water flow type codes. |
| **zz_meteoparam** | Meteorological parameter codes. |
| **zz_staff** | Field staff names for import. |
| **zz_interlab4_obsid_assignment** | Cached obsid assignments for Interlab4 import. |

### System / metadata

| Table | Description |
|---|---|
| **about_db** | Database metadata and column descriptions. |
| **spatial_history** | Spatial history log for obs_points geometry changes. |

---

## Cascading deletes and renames (v2.0)

In v2.0, all foreign keys from data tables back to `obs_points` and `obs_lines` have `ON DELETE CASCADE` and `ON UPDATE CASCADE`. This has two important consequences:

**Renaming an obsid** — if you update the `obsid` field of a row in `obs_points` or `obs_lines` (e.g. to correct a typo), the change propagates automatically to all related tables (`w_levels`, `stratigraphy`, `w_qual_lab`, `screen`, `w_logger_series`, etc.). No manual updates of child rows are needed.

**Deleting an observation point or line** — deleting a row from `obs_points` or `obs_lines` **permanently deletes all related data** across every table that references it. This includes water levels, logger series, stratigraphy, water quality, screen data, comments, and more. There is no undo. Make sure the deletion is intentional before confirming.

> In v1.x, attempting to delete an obs_point with related data would fail with a foreign key constraint error, protecting the data. In v2.0, the delete succeeds and takes all child rows with it.

---

## Database views

Spatial views are loaded as default layers in QGIS and provide filtered subsets of observation points that have specific data types:

| View | Description |
|---|---|
| **obs_p_w_lvl** | obs_points that have manual water level data in `w_levels` |
| **obs_p_w_lvl_logger** | obs_points that have logger data in `w_levels_logger` |
| **obs_p_w_strat** | obs_points that have stratigraphy data |
| **obs_p_w_qual_lab** | obs_points that have lab water quality data |
| **obs_p_w_qual_field** | obs_points that have field water quality data |
| **w_lvls_last_geom** | Latest water level measurement per obs_point with geometry |
| **w_levels_geom** | All water level measurements joined with obs_points geometry |
| **w_qual_lab_geom** | Water quality lab data with geometry |
| **w_qual_field_geom** | Water quality field data with geometry |
| **w_flow_momflow** | `w_flow` filtered to `flowtype = 'Momflow'` |
| **w_flow_aveflow** | `w_flow` filtered to `flowtype = 'Aveflow'` |
| **w_flow_accvol** | `w_flow` filtered to `flowtype = 'Accvol'` |

For full column descriptions, see [database-tables](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/database-tables) and [database-views](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/database-views).

---

## Legacy database design

The database design used in Midvatten plugin version 1.3.3 and earlier is documented on the [Legacy database historical](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Legacy-database-historical) page.
