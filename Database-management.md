Midvatten has seven database-management tools, all under **Midvatten ▸ Database management**. Use them to create a project database, keep it healthy, and load the default set of QGIS layers from it.

| You want to | Use |
|---|---|
| Start a brand-new SpatiaLite `.sqlite` file with the full Midvatten schema | [Create a new Midvatten project database](#create-a-new-midvatten-project-database) |
| Populate an existing PostgreSQL/PostGIS database with the Midvatten schema | [Make selected PostgreSQL database into a Midvatten project database](#make-selected-postgresql-database-into-a-midvatten-project-database) |
| Defragment the database and reclaim disk space after imports or deletes | [Vacuum the database](#vacuum-the-database) |
| Make a dated zip copy of a SpatiaLite database file | [Backup the database](#backup-the-database) |
| Add legacy tables (`w_qual_logger`, `spatial_history`, `tem_data`) to a database created before 2.0.0 | [Add non-essential data tables](#add-non-essential-data-tables) |
| Load the standard set of observation-data layers into the QGIS project | [Load default db-layers to qgis](#load-default-db-layers-to-qgis) |
| Fix an attribute table that stops at 100 rows in a SpatiaLite layer | [Fix 100-row attribute-table cap (refresh SpatiaLite layer statistics)](#fix-100-row-attribute-table-cap-refresh-spatialite-layer-statistics) |

Every example below uses the [[tutorial dataset|tutorial_data/README]]; the tables these tools create are described in [[Database-tables]].

---

### Create a new Midvatten project database
*Menu:* Midvatten ▸ Database management ▸ Create a new Midvatten project database · *Toolbar:* no · *Requires:* nothing — no database needs to be selected yet, since this creates one

**What it does.** Creates a new, empty SpatiaLite `.sqlite` file and loads the full Midvatten schema into it: all tables, views and triggers described in [[Database-tables]], the data-domain (`zz_*`) rows for the chosen locale, and the `obs_points`/`obs_lines` triggers that keep `geometry` and `east`/`north` in sync (see [[Import-data]]). It then registers the file as a SpatiaLite connection in QGIS and selects it as the active database in the Settings dock.

**Steps**

1. **Midvatten ▸ Database management ▸ Create a new Midvatten project database**. The **Create new Midvatten SpatiaLite database** dialog opens — the same Locale/EPSG/timezone layout as the PostGIS dialog shown under [Make selected PostgreSQL database into a Midvatten project database](#make-selected-postgresql-database-into-a-midvatten-project-database) below, plus a **Database path** row.
2. Pick **Locale:** — this selects which data-domain wording (`sv_SE` or `en_US`) is inserted, and pre-fills **EPSG code:** and the two timezone fields with sensible defaults for that locale.
3. Adjust **EPSG code:**, **Logger timezone (w_levels_logger):** and **Levels timezone (w_levels):** if needed (see below).
4. Set **Database path:**, or click **Browse…** to pick a location and file name (default `midv_obsdb.sqlite`).
5. Click **OK**. If a file already exists at that path the plugin refuses with *"A database with the chosen name already existed. Cancelling..."* — pick a different path.

**Options**

| Control | Meaning | Default |
|---|---|---|
| **Locale:** | Language used when inserting the default `zz_*` data-domain rows; also drives the defaults below | system locale (`sv_SE` or `en_US`) |
| **EPSG code:** | Coordinate reference system for `obs_points.geometry` and the other geometry columns | `3006` for `sv_SE`, `4326` otherwise |
| **Logger timezone (w_levels_logger):** | Text noted against `w_levels_logger.date_time` in the database's own metadata (`about_db`), documenting what timezone logger downloads are stored in; the plugin does not convert values by this setting | `UTC+1` for `sv_SE`, empty otherwise |
| **Levels timezone (w_levels):** | Same, but noted against `w_levels.date_time`, and offered as a full IANA timezone list (e.g. `Europe/Stockholm`) | `Europe/Stockholm` for `sv_SE`, empty otherwise |
| **Database path:** / **Browse…** | Where the new `.sqlite` file is written | `midv_obsdb.sqlite` |

**What the timezones mean.** Midvatten stores date/times as plain text and does not convert between timezones on its own. The two timezone fields only document, in the database's own `about_db` metadata table, what timezone the values in `w_levels_logger.date_time` and `w_levels.date_time` are recorded in — this is informational for whoever reads the database later, not a conversion setting.

**Notes and messages.** SpatiaLite 4 or newer is required; on an older SpatiaLite install the plugin refuses with *"This database needs SpatiaLite 4 or newer, which is not available in your QGIS install. Update QGIS or install a newer SpatiaLite to create the database."* The new database is vacuumed once as the final step of creation.

**Data written.** A full set of tables, views and triggers (see [[Database-tables]]); `zz_*` data-domain rows for the chosen locale; `about_db` (schema and column descriptions, including the two timezone notes).

---

### Make selected PostgreSQL database into a Midvatten project database
*Menu:* Midvatten ▸ Database management ▸ Make selected PostgreSQL database into a Midvatten project database · *Toolbar:* no · *Requires:* nothing in the actions list, but in practice: the `psycopg2` Python package, a PostgreSQL connection selected in the Settings dock's **DB** tab, and a schema chosen in that dock's **Schema** combo

**What it does.** Populates the PostgreSQL database and schema currently selected in the [[Settings]] dock with the Midvatten schema: creates the `postgis` extension if missing, creates the schema if it does not already exist, and then creates all the tables, views and triggers described in [[Database-tables]], the `zz_*` data-domain rows for the chosen locale, and the `midv_to_instant()` helper function that the PostgreSQL backend uses in place of SQLite's lenient date casting.

**Steps**

1. Create a PostgreSQL connection under **QGIS ▸ Layer ▸ Add Layer ▸ Add PostGIS Layers…** if you have not already.
2. Open the Settings dock (see [[Settings]]), go to the **DB** tab, set **Database type** to `postgis`, and pick a **Connections** entry and the target **Schema**.
3. **Midvatten ▸ Database management ▸ Make selected PostgreSQL database into a Midvatten project database**. The **Create new Midvatten PostGIS database** dialog opens.

   ![Create a new PostGIS Midvatten database](images/2.0.0/db_new_postgis_dialog.png)

4. Pick **Locale:**, adjust **EPSG code:**, **Logger timezone (w_levels_logger):** and **Levels timezone (w_levels):** as for the SpatiaLite dialog above.
5. Click **OK**.

**Options**

Same four controls as [Create a new Midvatten project database](#create-a-new-midvatten-project-database) — Locale, EPSG code, Logger timezone (w_levels_logger), Levels timezone (w_levels) — there is no path field, since the target is the PostgreSQL connection and schema already chosen in the Settings dock.

**Notes and messages.** Without `psycopg2` available, PostgreSQL support is unavailable and the Settings dock reports it (it is included in official QGIS installers). If no PostgreSQL connection is currently selected the tool does not run and the Settings dock is where you fix it — *"Database setting was empty. Check DB tab in Midvatten settings."* If the selected connection is not a PostgreSQL one, creation stops with *"Database type postgis not selected, check Midvatten settings!"*

> **Changed in 2.0.0:** PostgreSQL/PostGIS databases now support configurable schemas — pick any schema in the Settings dock's **Schema** combo, not just `public`, so several Midvatten projects can share one PostgreSQL server without table-name conflicts.

**Data written.** The `postgis` extension (schema `public`); the target schema if it did not exist; all tables, views and triggers (see [[Database-tables]]); `zz_*` data-domain rows; the `midv_to_instant()` function; `about_db`.

---

### Vacuum the database
*Menu:* Midvatten ▸ Database management ▸ Vacuum the database · *Toolbar:* no · *Requires:* a database selected in Settings

**What it does.** Reclaims disk space and defragments the database. On SpatiaLite this runs `VACUUM`; on PostgreSQL/PostGIS it runs `VACUUM ANALYZE`, which also refreshes the query planner's statistics.

**Steps**

1. **Midvatten ▸ Database management ▸ Vacuum the database**.

It is worth running after deleting a large amount of data, or after a series of imports — the import tools use temporary tables internally, and their removal is what vacuuming reclaims.

**Options**

None — this action takes no dialog.

**Notes and messages.** No message-bar confirmation is shown; the operation completes silently. On a large database it can take a noticeable amount of time.

**Data written.** None (no schema or row changes; SpatiaLite may shrink the file on disk).

---

### Backup the database
*Menu:* Midvatten ▸ Database management ▸ Backup the database · *Toolbar:* no · *Requires:* a database selected in Settings

**What it does.** For a SpatiaLite database, writes a timestamped zip copy of the database file into the same folder as the original. PostgreSQL/PostGIS databases are not backed up by this tool — use `pg_dump` or another PostgreSQL backup method outside the plugin.

**Steps**

1. **Midvatten ▸ Database management ▸ Backup the database**.
2. On SpatiaLite, a file named `<original file name><YYYYMMDDTHHMM>.zip` appears next to the database, and the message bar confirms it.

   ![Message bar confirming the database backup was written](images/2.0.0/db_backup_message.png)

   The screenshot shows a "3 more" badge in the message bar — that is QGIS collapsing earlier, unrelated messages from the same session, not part of the backup confirmation itself.

**Options**

None — this action takes no dialog.

**Notes and messages.** SpatiaLite backup confirms with *"Database backup was written to %s "* (the path is filled in). Running it against a PostgreSQL/PostGIS database instead shows *"Backup of PostGIS database not supported yet!"* and writes nothing.

**Data written.** SpatiaLite: a new `.zip` file next to the database. PostgreSQL/PostGIS: none.

---

### Add non-essential data tables
*Menu:* Midvatten ▸ Database management ▸ Add non-essential data tables · *Toolbar:* no · *Requires:* a database selected in Settings

**What it does.** Adds `w_qual_logger`, `spatial_history` and `tem_data` to a database that was created before 2.0.0 and therefore does not already have them. Databases created with [Create a new Midvatten project database](#create-a-new-midvatten-project-database) or [Make selected PostgreSQL database into a Midvatten project database](#make-selected-postgresql-database-into-a-midvatten-project-database) on 2.0.0 already have these tables, so running this tool on them is a harmless no-op backfill.

**Steps**

1. **Midvatten ▸ Database management ▸ Add non-essential data tables**.
2. Load the new tables into the project with [Load data tables to qgis](Utilities#load-data-tables-to-qgis) once the message bar confirms.

**Options**

None — this action takes no dialog.

**Notes and messages.** Confirms with *"Tables added. Load tables using Midvatten>Utilities>Load data tables to qgis."*

**Data written.** `w_qual_logger`, `spatial_history`, `tem_data` (see [[Database-tables]]).

---

### Load default db-layers to qgis
*Menu:* Midvatten ▸ Database management ▸ Load default db-layers to qgis, and also directly on the top-level **Midvatten** menu · *Toolbar:* no · *Requires:* a database selected in Settings

**What it does.** Adds a **Midvatten_OBS_DB** group to the QGIS layer panel with the standard set of observation layers, applies each layer's default style, and — if `obs_points` and `screen` are both loaded — registers a `Screens` relation between them so the `obs_points` attribute form gains a **Screens** tab showing that point's filter/screen intervals. Running the tool again refreshes the group.

**Steps**

1. **Midvatten ▸ Database management ▸ Load default db-layers to qgis**.
2. The **Midvatten_OBS_DB** group appears with these layers: `screen`, `stratigraphy`, `w_levels`, `w_flow`, `w_qual_lab`, `w_qual_field`, `comments`, `obs_lines`, `obs_points`, `obs_p_w_qual_field`, `obs_p_w_qual_lab`, `obs_p_w_lvl`, `obs_p_w_lvl_logger`, `obs_p_w_strat`, `w_lvls_last_geom`. `obs_p_w_lvl_logger` and `w_lvls_last_geom` load unchecked (not initially visible).
3. Open the `obs_points` attribute form for a feature to see the **Screens** tab (or **Filter** in a Swedish-locale QGIS).

**Options**

None — this action takes no dialog.

**Notes and messages.** If `screen` is missing from the database, the **Screens** tab still appears but shows a placeholder message explaining that the screen table is not present and inviting you to migrate the database (see [Upgrading a 1.x database](#upgrading-a-1x-database)). If the relation could not be created for any other reason, the plugin logs *"Failed to create obs_points_screen relation"*.

> **Changed in 2.0.0:** a **Screens** tab, linked to `obs_points` through this relation, was added to the loaded form.

**Data written.** None in the database; adds layers, a group, styles and a relation to the QGIS project.

---

### Fix 100-row attribute-table cap (refresh SpatiaLite layer statistics)
*Menu:* Midvatten ▸ Database management ▸ Fix 100-row attribute-table cap (refresh SpatiaLite layer statistics) · *Toolbar:* no · *Requires:* a database selected in Settings

**What it does.** SpatiaLite only. Some SpatiaLite databases — notably ones migrated from an older version, and ones created by [Create a new Midvatten project database](#create-a-new-midvatten-project-database) — end up with a geometry column registered in `geometry_columns` but no matching row in `geometry_columns_statistics`. QGIS's SpatiaLite provider then reports a feature count of 0 for that layer, which caps the attribute table's row cache at 100 rows. This tool runs `RecoverGeometryColumn` for every registered geometry column (which seeds the missing statistics row) followed by `UpdateLayerStatistics`, fixing the row count.

**Steps**

1. **Midvatten ▸ Database management ▸ Fix 100-row attribute-table cap (refresh SpatiaLite layer statistics)**.
2. Reload the affected layer(s) — for example with [Load default db-layers to qgis](#load-default-db-layers-to-qgis) — to see the full row count in the attribute table.

**Options**

None — this action takes no dialog.

**Notes and messages.** Confirms with *"Layer statistics refreshed. Reload the default layers (or the single layer) to see the full row count."* Run against a PostgreSQL/PostGIS database, it is a no-op — PostGIS is not affected by this issue — and reports *"This fix only applies to SpatiaLite databases. No action taken."* If `geometry_columns` cannot be read at all, it reports *"Could not read geometry_columns — is this a SpatiaLite database?"*

**Data written.** SpatiaLite metadata tables `geometry_columns_statistics` (and `geometry_columns` via `RecoverGeometryColumn`) — no user data is changed.

---

## Upgrading a 1.x database

Moving a Midvatten 1.x database to this release is a one-time migration, and the plugin does not do it for you. SpatiaLite databases are migrated with [Export to another spatialite database](Export-data#export-to-another-spatialite-database), which writes a new file on the current schema, and PostgreSQL/PostGIS databases by running `definitions/upgrade_postgresql_ai_test.sql` once as the database owner — both paths are described step by step on [[Upgrading a 1.x database|Upgrading-a-1.x-database]].

## Migrating between SpatiaLite and PostGIS

To move a database between the two backends:

1. Create the target database — [Create a new Midvatten project database](#create-a-new-midvatten-project-database) for SpatiaLite, or [Make selected PostgreSQL database into a Midvatten project database](#make-selected-postgresql-database-into-a-midvatten-project-database) for PostGIS.
2. Export each table you need from the source database with [Export to a set of csv files](Export-data#export-to-a-set-of-csv-files).
3. Select the target database in Settings, then import each exported `.csv` file with [Import data using general csv format](Import-data#import-data-using-general-csv-format), starting with the `zz_*` data-domain tables, then `obs_points` and `obs_lines`, then the remaining tables.
