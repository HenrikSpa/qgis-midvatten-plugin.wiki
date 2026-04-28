# Database views

A number of predefined views exist in the Midvatten database. They are used as spatial layers in QGIS and for plotting.

---

## Spatial views loaded as default layers

These views are loaded by **Midvatten → Load default db-layers to QGIS** (F7):

| View | Description |
|---|---|
| **obs_p_w_lvl** | obs_points that have manual water level data in `w_levels` |
| **obs_p_w_lvl_logger** | obs_points that have logger data in `w_levels_logger` |
| **obs_p_w_strat** | obs_points that have stratigraphy data (includes `h_toc`, `h_gs`) |
| **obs_p_w_qual_lab** | obs_points that have lab water quality data in `w_qual_lab` |
| **obs_p_w_qual_field** | obs_points that have field water quality data in `w_qual_field` |
| **w_lvls_last_geom** | Latest water level measurement per obs_point with geometry |

---

## Spatial views — not loaded as default layers

These views join measurement tables with `obs_points` geometry and can be used in QGIS for mapping or time series analysis (e.g. with the Temporal Controller or for creating isolines):

| View | Description |
|---|---|
| **w_levels_geom** | All rows from `w_levels` with obs_points geometry |
| **w_qual_lab_geom** | All rows from `w_qual_lab` with obs_points geometry |
| **w_qual_field_geom** | All rows from `w_qual_field` with obs_points geometry |

---

## Non-spatial views — not loaded as default layers

Convenience views for water flow time series plotting:

| View | Description |
|---|---|
| **w_flow_aveflow** | `w_flow` filtered to `flowtype = 'Aveflow'` |
| **w_flow_momflow** | `w_flow` filtered to `flowtype = 'Momflow'` |
| **w_flow_accvol** | `w_flow` filtered to `flowtype = 'Accvol'` |

These make it easy to set up time series plots for each flow measurement type separately.

---

## Creating custom views

You can define additional views in the database using the QGIS Database Manager (DB Manager) or any SQLite/PostgreSQL client. Custom views are a useful way to create filtered subsets for plotting or reporting without changing the base tables.

---

## Historical note

Before plugin version 1.1, a set of predefined non-spatial water quality views existed (e.g. `w_qual_lab_ph`, `w_qual_lab_kond`). These were removed when the Custom Plots feature was introduced, since custom plots make per-parameter views unnecessary.
