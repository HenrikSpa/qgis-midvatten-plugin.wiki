What the database enforces on its own, independent of the plugin: primary keys, foreign keys and their cascades, unique indexes, and the triggers that keep coordinates and geometry in step. Everything on this page applies equally when you edit through the QGIS attribute table, through the DB Manager, or from a SQL client.

Related pages: [[Database-tables]] for the column definitions, [[Database]] for the design behind them, [[Database-views]] for the views.

## Primary keys

Most tables are keyed on the natural identifiers of the observation rather than on a surrogate id.

| Table | Primary key |
|---|---|
| `obs_points`, `obs_lines` | `obsid` |
| `w_levels`, `w_levels_logger`, `comments` | `obsid`, `date_time` |
| `stratigraphy` | `obsid`, `stratid` |
| `w_flow` | `obsid`, `instrumentid`, `flowtype`, `date_time` |
| `meteo` | `obsid`, `instrumentid`, `parameter`, `date_time` |
| `w_qual_field` | `obsid`, `date_time`, `parameter`, `unit` |
| `w_qual_logger` | `obsid`, `date_time`, `instrument`, `parameter`, `unit` |
| `w_qual_lab`, `s_qual_lab` | `report`, `parameter` |
| `seismic_data`, `vlf_data` | `obsid`, `length` |
| `zz_interlab4_obsid_assignment` | `specifik_provplats`, `provplatsnamn` |
| `zz_capacity`, `zz_capacity_plots` | `capacity` |
| `zz_flowtype` | `type` |
| `zz_meteoparam` | `parameter` |
| `zz_screen_plots` | `screenshort` |
| `zz_staff` | `staff` |
| `zz_strat` | `geoshort` |
| `zz_stratigraphy_plots` | `strata` |
| `about_db`, `screen`, `w_logger_series`, `tem_data`, `profile_images`, `spatial_history` | a generated `id` |

The tables with a generated `id` are `INTEGER PRIMARY KEY AUTOINCREMENT` on SpatiaLite and `SERIAL` on PostgreSQL. Where the natural key still has to hold, it is expressed as a unique index instead — `screen` on `(obsid, screenid)`, `tem_data` on `(obsid, inversion_name, length)`, `profile_images` on `(obsid, alias)`.

Three tables have no uniqueness beyond their `id`: `w_logger_series`, because the same logger may be deployed at the same point more than once; `spatial_history`, because it is an append-only record; and `about_db`, which is a log.

## Foreign keys and cascades

Every foreign key in the schema, with the exact clauses from `definitions/create_db.sql`.

| From | To | On update | On delete |
|---|---|---|---|
| `comments.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `meteo.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `s_qual_lab.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `spatial_history.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `stratigraphy.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `w_flow.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `w_levels.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `w_levels_logger.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `w_logger_series.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `w_qual_field.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `w_qual_lab.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `w_qual_logger.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `zz_interlab4_obsid_assignment.obsid` | `obs_points.obsid` | CASCADE | CASCADE |
| `screen.obsid` | `obs_points.obsid` | *(none)* | *(none)* |
| `profile_images.obsid` | `obs_lines.obsid` | CASCADE | CASCADE |
| `seismic_data.obsid` | `obs_lines.obsid` | CASCADE | CASCADE |
| `tem_data.obsid` | `obs_lines.obsid` | CASCADE | CASCADE |
| `vlf_data.obsid` | `obs_lines.obsid` | CASCADE | CASCADE |
| `w_levels_logger.series_id` | `w_logger_series.id` | *(none)* | CASCADE |
| `w_flow.flowtype` | `zz_flowtype.type` | *(none)* | *(none)* |
| `meteo.parameter` | `zz_meteoparam.parameter` | *(none)* | *(none)* |
| `zz_capacity_plots.capacity` | `zz_capacity.capacity` | *(none)* | *(none)* |

That is the complete list. Any other apparent link between tables — `stratigraphy.geoshort` to `zz_strat`, `screen.screenshort` to `zz_screen_plots`, `obs_points.capacity` and `stratigraphy.capacity` to `zz_capacity`, any `staff` column to `zz_staff` — is a naming convention that the plugin honours when it draws a plot, not something the database checks. See [[Data-domains]].

### Foreign keys have to be switched on in SpatiaLite

SQLite ignores foreign keys unless the connection asks for them. The plugin issues `PRAGMA foreign_keys = ON` when it needs enforcement, but **another SQL client will not do this for you**: open a Midvatten `.sqlite` file in a tool that leaves the pragma at its default and you can insert an orphan row or delete a parent without any of the behaviour described below. PostgreSQL always enforces its constraints.

### What this means when you edit

**Renaming an `obsid`.** Change `obsid` on an `obs_points` or `obs_lines` row and every child row follows, in one transaction, without you touching them: water levels, logger series and their readings, stratigraphy, water quality, flow, meteo, comments, spatial history, geophysics, profile images, and the Interlab4 assignment table. This is the supported way to correct a mistyped identifier.

The exception is `screen`. Its foreign key has no `ON UPDATE CASCADE`, so renaming a point leaves its screen rows pointing at the old identifier. With foreign keys enforced, the rename is refused while screen rows exist; with them off, the screen rows are silently orphaned. Update `screen.obsid` yourself, before or after the rename.

**Deleting an observation point or line.** The delete takes every child row with it, across every table above. There is no confirmation beyond the one QGIS gives you and no undo once the edit session is committed. Again `screen` is the exception, and again it will either block the delete or be left behind.

**Deleting a logger series.** Deleting a `w_logger_series` row deletes its `w_levels_logger` readings, because `series_id` cascades on delete. This is how a logger import is reverted. Readings with a NULL `series_id` — rows inserted by direct SQL, or imported before schema 1.10.0 and migrated without a series — belong to no series and are unaffected.

**Removing a data domain value.** `zz_flowtype`, `zz_meteoparam` and `zz_capacity` rows cannot be deleted while `w_flow`, `meteo` or `zz_capacity_plots` still reference them; there is no cascade on those keys. Delete the referencing rows first, or keep the domain value.

## Unique indexes

Beyond the primary keys, the schema creates unique indexes that decide when two rows are the same reading. Seven of them evaluate an *expression* rather than a bare column, which is why they differ between backends.

| Index | Table | SpatiaLite | PostgreSQL/PostGIS |
|---|---|---|---|
| `uq_w_levels_obsid_dt` | `w_levels` | `(obsid, datetime(date_time))` | `(obsid, midv_to_instant(date_time))` |
| `uq_w_levels_logger_obsid_dt` | `w_levels_logger` | `(obsid, datetime(date_time))` | `(obsid, midv_to_instant(date_time))` |
| `uq_comments_obsid_dt` | `comments` | `(obsid, datetime(date_time))` | `(obsid, midv_to_instant(date_time))` |
| `uq_w_flow_obsid_dt` | `w_flow` | `(obsid, flowtype, instrumentid, datetime(date_time))` | `(obsid, flowtype, instrumentid, midv_to_instant(date_time))` |
| `uq_meteo_obsid_dt` | `meteo` | `(obsid, parameter, instrumentid, datetime(date_time))` | `(obsid, parameter, instrumentid, midv_to_instant(date_time))` |
| `w_qual_field_unit_unique_index_null` | `w_qual_field` | `(obsid, parameter, datetime(date_time), COALESCE(unit, '<NULL>'))` | `(obsid, parameter, midv_to_instant(date_time), COALESCE(unit, '<NULL>'))` |
| `w_qual_logger_unit_unique_index_null` | `w_qual_logger` | `(obsid, parameter, instrument, datetime(date_time), COALESCE(unit, '<NULL>'))` | `(obsid, parameter, instrument, midv_to_instant(date_time), COALESCE(unit, '<NULL>'))` |

Three more are plain column indexes backing a natural key: `screen (obsid, screenid)`, `tem_data (obsid, inversion_name, length)` and `profile_images (obsid, alias)`.

Two details worth knowing.

**Timestamps are compared as parsed instants.** `2024-05-01 08:00` and `2024-05-01 08:00:00` are the same reading as far as these indexes are concerned, even though the primary key on the raw text would let both exist. Resolution is one second on both backends. A `date_time` that neither expression can parse yields NULL, and NULLs do not collide — such a row escapes the index instead of being rejected.

**A missing `unit` still collides.** In the two `*_unit_unique_index_null` indexes, `COALESCE(unit, '<NULL>')` maps a NULL unit onto a literal string. Without it, two rows differing only by a missing unit would both be accepted, because SQL treats NULLs as distinct in a unique index.

The `Unique:` lines on [[Database-tables]] are read back from a live database with `PRAGMA index_info`, which cannot name a column that appears inside an expression. Those lines therefore omit the `date_time` and `unit` parts; the table above is the full definition.

There are also several non-unique indexes purely for speed — `idx_wquallab_odtp`, `idx_wquallab_odtpu`, `idx_wqualfield_odtpu`, `idx_wlvllogger_series`, `idx_wlogger_series_obsid`, `idx_wflow_oif`, `idx_wflow_ofi`. They constrain nothing.

## Coordinate and geometry triggers on `obs_points`

`obs_points` stores a position twice: as `east`/`north` numbers and as a `geometry`. Four triggers keep the two in step, so you can move a point on the map or type coordinates into the attribute table and the other representation follows.

| Trigger | Fires | Effect |
|---|---|---|
| `after_insert_obs_points_geom_fr_coords` | after INSERT | if `east` and `north` are set and `geometry` is NULL, builds the point from the coordinates, using the SRID registered for `obs_points` |
| `after_insert_obs_points_coords_fr_geom` | after INSERT | if `geometry` is set and both `east` and `north` are NULL, writes `X(geometry)` and `Y(geometry)` into them |
| `after_update_obs_points_geom_fr_coords` | after UPDATE | if `east` or `north` changed, or either went from NULL to a value, rebuilds `geometry` — but only when both coordinates are non-NULL |
| `after_update_obs_points_coords_fr_geom` | after UPDATE | if `geometry` changed, rewrites `east` and `north` from it |

On SpatiaLite these are `CREATE TRIGGER` statements using `MakePoint`, `X()` and `Y()` (`definitions/insert_obs_points_triggers.sql`). On PostGIS each one is a plpgsql function plus a trigger that calls it, using `ST_SetSRID(ST_MakePoint(...))`, `ST_X`, `ST_Y` and `ST_Equals` (`definitions/insert_obs_points_triggers_postgis.sql`).

Three consequences.

- **On insert, the triggers only fill a gap.** Supply both coordinates *and* a geometry that disagree with each other and neither trigger fires; the row keeps both as given. Supply one, and the other is derived.
- **On update, `east`/`north` win over `geometry` when both change in the same statement.** The geometry-from-coordinates trigger is created first and fires first, replacing the geometry with one built from the new coordinates; the coordinate-from-geometry trigger then reads that geometry back. The position you end up with is the one the coordinates describe.
- **A point with only `east`/`north` and no `geometry` becomes mappable as soon as it is inserted.** This is what makes a csv import with plain coordinate columns produce a usable layer.

`obs_lines` has no equivalent: a line has no single pair of coordinates, so its geometry is the only representation.

SpatiaLite databases carry many more triggers than these — names beginning `ggi_`, `ggu_`, `tmi_`, `tmu_`, `tmd_`, `gc*_`, `vt*_`, `vwgc*_`. Those are SpatiaLite's own metadata and geometry bookkeeping, created by `InitSpatialMetadata()`. The `vw_ins_*`, `vw_upd_*` and `vw_del_*` triggers belong to the `view_obs_points` and `view_obs_lines` wrappers; see [[Database-views]].

## PostgreSQL functions

A PostGIS Midvatten database has functions a SpatiaLite one does not.

**`midv_to_instant(text) RETURNS timestamp`** casts a `date_time` string to a timestamp and returns NULL when the cast fails, instead of raising. It is declared `IMMUTABLE` so it can be used in the expression indexes above, and it is created *before* the index block, because those indexes reference it. The plugin executes its definition inline from `tools/create_db.py` rather than loading it from a `.sql` file: the file loader splits statements on `;`, which would truncate a plpgsql body at the first semicolon inside it. Databases upgraded with `definitions/upgrade_postgresql_ai_test.sql` get the same definition.

The NULL-on-failure behaviour is deliberate and mirrors SQLite's `datetime()`. A plain `::timestamp` cast would abort an insert on a malformed date; returning NULL lets the row through and simply leaves it outside the uniqueness check.

**`median(anyelement)`** is an aggregate built from a helper function `_final_median`, created at database creation from `definitions/insert_functions_postgis.sql`. On PostgreSQL 17 and later the plugin uses `definitions/insert_functions_postgis_pg17.sql` instead, which is the same aggregate written against `anycompatible`/`anycompatiblearray` — the older polymorphic types were removed in that release. The plugin falls back to the other file if the first one fails. Reports and plots that need a median use this aggregate on PostgreSQL and a plain SQL query on SpatiaLite.

**The four trigger functions** listed above, `after_insert_obs_points_geom_fr_coords` and friends, exist only to back the triggers.

## Constraints when moving data between databases

**Export to another spatialite database** (see [[Export-data]]) copies the data domains first, then the `obs_points` group, then the `obs_lines` group, then the extra data tables — parents before children. Within each table it works inside a transaction with `PRAGMA defer_foreign_keys = ON`, which keeps enforcement on but postpones the check to COMMIT, so a lookup table can be emptied and refilled mid-copy without a referencing row ever being seen as orphaned.

If you write your own copy script, do the same. Copying in the wrong order with foreign keys enforced fails; copying with them switched off entirely can leave real orphans behind.

`w_qual_logger`, `spatial_history` and `tem_data` are ordinary tables in every database created with 2.0.0, with the same primary and foreign keys as the rest of the schema. A database created by Midvatten 1.x lacks them until the one-time migration described on [[Upgrading a 1.x database|Upgrading-a-1.x-database]] has been run — the SpatiaLite export creates them in the new file, and the PostgreSQL upgrade script adds them in place, deduplicating first so the `w_qual_logger` unique index can be built on the parsed instant like everywhere else.
