A Midvatten database ships with three families of views: spatial views that give a measurement table the geometry of its observation point, the two `view_obs_*` wrappers that work around a QGIS limitation on SpatiaLite, and three non-spatial convenience views over `w_flow`. They are defined in `definitions/create_db.sql` and `definitions/qgis3_obsp_fix.sql`.

Related pages: [[Database-tables]] for the underlying columns, [[Database]] for the backend differences, [[Database-management]] for **Load default db-layers to qgis**.

## The `rowid` rule

QGIS needs a stable integer key before it will load a view as a layer. Every spatial view in a SpatiaLite database therefore selects the parent's `rowid` as a column of its own and is registered in `views_geometry_columns` with `rowid` as the view row id and `read_only = 1`.

The PostGIS definitions of the same views are otherwise identical but **omit the `rowid` column** — PostgreSQL has no such pseudo-column to expose, and QGIS handles PostGIS views without it. So a query written against a SpatiaLite view that mentions `rowid` will not run unchanged against the PostGIS view of the same name.

All of these views are read-only. The exception is the pair of `view_obs_*` views, which carry INSTEAD OF triggers.

## Spatial views loaded as default layers

**Load default db-layers to qgis** (see [[Database-management]]) puts these into the **Midvatten_OBS_DB** group alongside the `obs_points` and `obs_lines` layers and the plain data tables. They exist so the map can show which observation points actually have a given kind of data.

### obs_p_w_lvl

The `obs_points` rows that have at least one row in `w_levels`. Columns: `rowid` (SpatiaLite only), `obsid`, `geometry`. Loaded and visible by default.

### obs_p_w_lvl_logger

The `obs_points` rows that have at least one row in `w_levels_logger`. Columns: `rowid` (SpatiaLite only), `obsid`, `geometry`. Loaded but **not** visible by default — switch it on in the layer tree.

Written as an `EXISTS` subquery rather than a join, so it does not need `DISTINCT` over what is usually the largest table in the database.

### obs_p_w_strat

The `obs_points` rows that have at least one row in `stratigraphy`. Columns: `rowid` (SpatiaLite only), `obsid`, `h_toc`, `h_gs`, `geometry`. The two elevation columns are carried along because stratigraphy symbology and the 3D export need them. Loaded and visible by default.

### obs_p_w_qual_lab

The `obs_points` rows that have at least one row in `w_qual_lab`. Columns: `rowid` (SpatiaLite only), `obsid`, `geometry`. Loaded and visible by default.

### obs_p_w_qual_field

The `obs_points` rows that have at least one row in `w_qual_field`. Columns: `rowid` (SpatiaLite only), `obsid`, `geometry`. Loaded and visible by default.

### w_lvls_last_geom

One row per `obsid`: the latest `w_levels` measurement, with `h_tocags` and the point geometry. Columns: `rowid` (SpatiaLite only), `obsid`, `date_time`, `meas`, `level_masl`, `h_tocags`, `geometry`. Loaded but **not** visible by default.

The two backends reach the same result differently. SpatiaLite uses `MAX(date_time) ... GROUP BY obsid`, relying on SQLite's bare-column rule to return the row that produced the maximum. PostgreSQL has no such rule, so its definition joins against a `SELECT obsid, max(date_time) GROUP BY obsid` subquery. Note that both compare `date_time` as text: this picks the lexically largest value, which is the true latest measurement only while the timestamps are written in a sortable form such as `YYYY-MM-DD HH:MM:SS`.

## Spatial views not loaded by default

These attach `obs_points` geometry to *every* row of a measurement table, not just to one row per point. They are useful for time-aware maps (the QGIS Temporal Controller), for interpolation, and for exporting a measurement series with coordinates. Add them from the browser or with **Layer ▸ Add Layer**.

### w_levels_geom

All `w_levels` rows joined to `obs_points` geometry. Columns: `rowid` (SpatiaLite only), `obsid`, `date_time`, `meas`, `h_toc`, `level_masl`, `geometry`. Inner join, so measurements whose `obsid` has no point are not shown.

### w_qual_lab_geom

All `w_qual_lab` rows with `obs_points` geometry. Columns: `rowid` (SpatiaLite only), `obsid`, `depth`, `report`, `staff`, `date_time`, `anameth`, `parameter`, `reading_txt`, `reading_num`, `unit`, `geometry`. Note that `project` and `comment` are not carried through.

### w_qual_field_geom

All `w_qual_field` rows with `obs_points` geometry. Columns: `rowid` (SpatiaLite only), `obsid`, `staff`, `date_time`, `instrument`, `parameter`, `reading_num`, `reading_txt`, `unit`, `comment`, `geometry`. This one is a `LEFT JOIN`, so field measurements survive in the view even when the matching `obs_points` row is missing — such rows appear with no geometry.

## Non-spatial views over `w_flow`

`w_flow` mixes three kinds of reading in one table, distinguished by `flowtype`. Plotting them together is rarely what you want, so each type gets a view. All three are identical apart from the filter, and are created on both backends.

### w_flow_momflow

`w_flow` where `flowtype = 'Momflow'` — momentary flow rate. Columns: `obsid`, `instrumentid`, `date_time`, `reading`, `unit`, `comment`.

### w_flow_aveflow

`w_flow` where `flowtype = 'Aveflow'` — average flow since the previous reading. Same columns. **Calculate Aveflow from Accvol** (see [[Edit-data]]) is what usually fills these rows.

### w_flow_accvol

`w_flow` where `flowtype = 'Accvol'` — accumulated volume, as read off a totalising meter. Same columns.

## The obs_points and obs_lines wrapper views

`view_obs_points` and `view_obs_lines` exist only in SpatiaLite databases. They are plain `SELECT rowid, <all columns>` wrappers over `obs_points` and `obs_lines`, registered in `views_geometry_columns`, plus three INSTEAD OF triggers each (`vw_ins_*`, `vw_upd_*`, `vw_del_*`) that forward inserts, updates and deletes to the underlying table. Editing the view therefore edits the table.

They are not created with the database. **Add obs_points/obs_lines view** (see [[Utilities]]) creates them, dropping any existing pair first; run against a PostGIS database it reports that the views are not needed. That utility page explains the QGIS problem they solve and when to load them instead of the base layers.

Because they are created on demand rather than at database creation, `Load default db-layers to qgis` loads `obs_points` and `obs_lines` themselves, not these views.

## Views you will also see in a SpatiaLite database

Listing the views of a `.sqlite` file shows several names the plugin never created: `geom_cols_ref_sys`, `spatial_ref_sys_all`, `vector_layers`, `vector_layers_auth`, `vector_layers_field_infos`, `vector_layers_statistics`. These belong to SpatiaLite's own metadata layer and are set up by `InitSpatialMetadata()`. Leave them alone.

## Adding your own views

Nothing stops you from defining more views with the DB Manager or any SQL client, and it is a good way to build a filtered subset for a plot or a report without touching the base tables. On SpatiaLite, remember the two steps above: select a `rowid` column, and insert a row into `views_geometry_columns` if the view is spatial and you want QGIS to load it.
