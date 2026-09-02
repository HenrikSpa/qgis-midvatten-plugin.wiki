A Midvatten project database is a normal spatial database that the plugin creates and then works with through ordinary SQL. There is no hidden state: everything the plugin knows about a project lives in these tables, and anything you can express in SQL you can do to them.

Two backends are supported.

- **SpatiaLite** — one `.sqlite` file, spatial support from the SpatiaLite extension. The usual choice for a single-user project. The file opens in [DB Browser for SQLite](https://sqlitebrowser.org/) or [spatialite-gui](https://www.gaia-gis.it/fossil/spatialite_gui/index).
- **PostgreSQL/PostGIS** — for shared or server deployments. The Midvatten tables live in a schema you choose, so several projects can share one server.

Both are created from the same `definitions/create_db.sql`, with a small number of dialect-specific lines; see [Backend differences](#backend-differences) below.

Related pages: [[Database-tables]] for every column, [[Database-views]] for the views, [[Database-constraints]] for keys, cascades and triggers, [[Data-domains]] for the `zz_*` lookup tables.

## Design principles

**`obsid` is the key.** Every observation object carries a text identifier you choose, and every measurement refers to it. There are no surrogate object ids to keep track of: an `obsid` is what you type into an import file, what you select on the map, and what a plot is labelled with.

**`obs_points` and `obs_lines` are the two parents.** `obs_points` holds wells, boreholes, springs, gauges and barometers; `obs_lines` holds seismic, VLF and TEM profiles and section lines. Every data table hangs off one of them. The two `obsid` namespaces are independent — a point and a line may share an identifier.

**Children cascade on the parent's `obsid`.** The foreign keys from data tables to `obs_points` and `obs_lines` are declared `ON UPDATE CASCADE ON DELETE CASCADE`. Correcting a mistyped `obsid` on the parent rewrites it everywhere; deleting a parent deletes all of its data. The one exception is `screen`, whose foreign key is a plain reference without cascade clauses. [[Database-constraints]] lists each key and what it means when you edit.

**One reading per `obsid` per second.** The measurement tables are keyed on `obsid` and `date_time`, but a primary key on raw text would let `2024-05-01 08:00:00` and `2024-05-01 08:00` coexist as two readings of the same moment. Unique indexes therefore compare the *parsed instant* rather than the string: `datetime(date_time)` on SpatiaLite, `midv_to_instant(date_time)` on PostgreSQL. Second resolution is what both expressions produce, so two readings for the same point within the same second collide on either backend. A `date_time` that cannot be parsed evaluates to NULL and escapes the index rather than blocking the insert.

**`date_time` is stored raw.** The column is text and holds the timestamp as the import produced it. The plugin does not rewrite it into a canonical form, so what you exported from a logger is what you can read back. The time zone those strings are expressed in is recorded once per table in `about_db`, not per row, and no offset is stored on the value itself.

**Data domains guide, they rarely enforce.** The `zz_*` tables carry the vocabularies and the plot styles. Only three links are actual foreign keys; the rest are conventions, so an unrecognised code renders with a fallback style instead of rejecting your data. See [[Data-domains]].

## Schema version

This release creates and expects schema version **1.11.1**. The version is defined in `definitions/db_defs.py`; the plugin warns in the message bar when it opens a database older than that. To bring an existing database up to date, see [Upgrading a 1.x database](Installation#upgrading-a-1x-database).

| Schema version | Change |
|---|---|
| 1.9.0 | `tem_data` added. `w_qual_logger`, `s_qual_lab` and `spatial_history` became regular tables in every new database instead of optional extras. |
| 1.10.0 | `w_logger_series` added; `w_levels_logger` gained `series_id` and `created_at` and lost `source`, which moved to the series row. `s_qual_lab` promoted to a standard schema table. |
| 1.11.0 | Expression-based unique indexes on the tables keyed by `date_time`, so uniqueness is decided by the parsed instant rather than the raw string. |
| 1.11.1 | `midv_to_instant()` created on PostgreSQL before the index block, and the unique indexes normalised to use it. This is the version this release creates. |

## Diagram: observation objects, levels and history

```mermaid
erDiagram
    obs_points {
        text obsid PK
        point geometry
    }
    obs_lines {
        text obsid PK
        linestring geometry
    }
    obs_points ||--o{ w_levels : obsid
    obs_points ||--o{ w_logger_series : obsid
    obs_points ||--o{ w_levels_logger : obsid
    w_logger_series ||--o{ w_levels_logger : series_id
    obs_points ||--o{ stratigraphy : obsid
    obs_points ||--o{ screen : obsid
    obs_points ||--o{ comments : obsid
    obs_points ||--o{ spatial_history : obsid
```

`w_levels_logger` is reached two ways: every row belongs to an `obs_points` row, and a row imported by the plugin also belongs to a `w_logger_series` row. `series_id` is nullable, so rows inserted with plain SQL and no series are still valid.

## Diagram: quality, flow, geophysics and lookups

```mermaid
erDiagram
    obs_points ||--o{ w_qual_lab : obsid
    obs_points ||--o{ w_qual_field : obsid
    obs_points ||--o{ w_qual_logger : obsid
    obs_points ||--o{ s_qual_lab : obsid
    obs_points ||--o{ w_flow : obsid
    obs_points ||--o{ meteo : obsid
    obs_points ||--o{ zz_interlab4_obsid_assignment : obsid
    obs_lines ||--o{ seismic_data : obsid
    obs_lines ||--o{ vlf_data : obsid
    obs_lines ||--o{ tem_data : obsid
    obs_lines ||--o{ profile_images : obsid
    zz_flowtype ||--o{ w_flow : flowtype
    zz_meteoparam ||--o{ meteo : parameter
    zz_capacity ||--o| zz_capacity_plots : capacity
```

Both diagrams show foreign keys only. Links to `zz_*` tables other than `w_flow.flowtype → zz_flowtype`, `meteo.parameter → zz_meteoparam` and `zz_capacity_plots.capacity → zz_capacity` are conventions, not foreign keys — `stratigraphy.geoshort → zz_strat`, `screen.screenshort → zz_screen_plots`, `obs_points.capacity → zz_capacity` and every `staff` column are all unenforced lookups. `zz_interlab4_obsid_assignment` carries the `zz_` prefix but is not a data domain: it maps laboratory sampling-point names onto obsids and its `obsid` column is a real cascading foreign key.

## Backend differences

The same schema, with these differences.

| | SpatiaLite | PostgreSQL/PostGIS |
|---|---|---|
| Storage | one `.sqlite` file | a schema inside a server database, created if missing |
| Auto-increment `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | `SERIAL` |
| Geometry column | `AddGeometryColumn(...)` | `ALTER TABLE ... ADD COLUMN geometry geometry(Point, <srid>)` |
| Row identity for QGIS | `ROWID` | `ctid` |
| Timestamp normalisation in indexes | built-in `datetime(date_time)` | `midv_to_instant(date_time)`, a plpgsql function the plugin creates |
| Coordinate ↔ geometry sync | four `CREATE TRIGGER` statements | four plpgsql functions plus their triggers |
| Foreign key enforcement | off by default; the plugin issues `PRAGMA foreign_keys = ON` | always enforced |
| Median in plots and reports | computed with a plain SQL query, no database function | a `median()` aggregate created at database creation, from `insert_functions_postgis.sql` (or `insert_functions_postgis_pg17.sql` on PostgreSQL 17 and later) |
| `view_obs_points` / `view_obs_lines` | created on request, and registered in `views_geometry_columns` with `rowid` | not created — PostGIS does not need them |

**`rowid` in views.** QGIS needs a stable integer key to treat a view as an editable layer. Every SpatiaLite view the plugin creates therefore selects `a.rowid AS rowid` and is registered in `views_geometry_columns` with `rowid` as the view row id. The PostGIS definitions of the same views omit that column. See [[Database-views]].

**`midv_to_instant()`.** On PostgreSQL the unique indexes need an `IMMUTABLE` function that returns NULL instead of raising on an unparseable string, mirroring what SQLite's `datetime()` does. `midv_to_instant(text) RETURNS timestamp` is that function. It is created inline by the plugin before the index block rather than from a `.sql` file, because the file loader splits statements on `;` and would truncate the function body. Databases upgraded with `definitions/upgrade_postgresql_ai_test.sql` get the same function.

## Legacy design

The database design used by Midvatten 1.3.3 and earlier is kept on [[Legacy-database-historical]] for reference. Do not use it as documentation for this release.
