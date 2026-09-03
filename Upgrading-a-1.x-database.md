# Upgrading a 1.x database

Midvatten 2.0.0 changed the database schema: `w_logger_series` replaces the `w_levels_logger.source` column, `screen`, `tem_data`, `profile_images`, `zz_screen_plots`, `w_qual_logger`, `s_qual_lab` and `spatial_history` are part of every new database, all `obsid` foreign keys cascade, and unique indexes forbid two readings for the same observation point and instant. A database created by Midvatten 1.x has none of that, so it needs a one-time migration before this release can work with it properly. The plugin does not migrate anything on its own — you run the migration once, deliberately, and it is described in full below.

## Who needs this, and how the plugin tells you

Every SpatiaLite `.sqlite` file and every PostgreSQL/PostGIS database created with Midvatten 1.x or earlier. When you select such a database in the [[Settings]] dock, Midvatten reads the creation string in `about_db`, compares the version it finds with the schema version this release expects, and reports in the QGIS message bar:

> The database version appears to be older than %s. An upgrade is suggested! See %s

The first `%s` is the expected schema version and the second is a link to [Database management ▸ Upgrading a 1.x database](Database-management#upgrading-a-1x-database), which points back here.

Two version numbers are involved and they are counted separately: **2.0.0** is the plugin version from `metadata.txt`, while **1.11.1** is the database schema version from `definitions/db_defs.py` — so the 2.0.0 plugin is the one that expects a 1.11.1 database, and the message above quotes the schema version, not the plugin version.

Databases created with 2.0.0 already are on schema 1.11.1 and need nothing.

## Before you start

- **SpatiaLite:** run **Midvatten ▸ Database management ▸ Backup the database** to write a dated `.zip` copy next to the file. Strictly speaking the SpatiaLite path never modifies the original — it creates a new file and copies into it — but a backup costs nothing and protects you against picking the wrong file afterwards.
- **PostgreSQL/PostGIS:** take a dump before running anything, for example `pg_dump -d <your_db> -Fc -f midvatten-before-upgrade.dump`. The PostgreSQL path changes the database in place and deletes duplicate rows (see the warning below), so this backup is not optional.
- Close anything else that has the database open, and make sure no Midvatten table is loaded in QGIS in edit mode.

## SpatiaLite

The supported route is **Export to another spatialite database**, which always creates a brand-new file on the current schema and copies your data into it. The original `.sqlite` file is never written to.

**Steps**

1. Select the database to migrate in the [[Settings]] dock, and make sure no Midvatten layer is in edit mode.
2. Select nothing in the map — an empty selection copies everything. (Selecting observation points and lines would export only a subset, which is not what you want for a migration.)
3. **Midvatten ▸ Export data from database ▸ Export to another spatialite database**. If the source database has rows sharing an obsid and a timestamp, a *Duplicate timestamps detected* question appears first, lists the affected tables with counts, explains that the exported database keeps only the earliest duplicate row per timestamp, and asks *"Continue with export?"*. Answer **No** if you would rather look at those rows first — [[Edit-data]] has a duplicate resolver for logger data — or **Yes** to let the export keep the earliest row of each group.
4. In the dialog — titled **Export to SpatiaLite database (all)** when nothing is selected — leave **EPSG code:** and the two timezone fields at the values pre-filled from the source database, set **Database path:** with **Browse…** to a file name that does not exist yet, and click **OK**.
5. A first progress dialog says *"Creating new database, please wait..."*, then the copy runs in a second one, *"Exporting data, please wait..."*, whose label names each table as it starts.
6. When it finishes you get *"Export done, see differences in log message panel"*. The log holds a table headed *"Tables with different number of rows:"* — compare those counts with the source before you archive anything.
7. In the [[Settings]] dock, select the **new** `.sqlite` file, then reload the layers with **Midvatten ▸ Database management ▸ Load default db-layers to qgis**. Archive the old file.

**What the migration gives you**

- The new file is created on schema **1.11.1**, so the old-database message stops.
- **Logger series.** The old `w_levels_logger.source` values become `w_logger_series` rows — one per distinct combination of `obsid` and `source` — each with `description` set to `Upgraded from Midv 1.x`, and every copied reading points at its series through `series_id`. `created_at` gets the column default, so it records the export time; the original import time is not recoverable.
- **New tables.** `screen` (with `diam_inner`/`diam_outer`) and `zz_screen_plots`, `tem_data`, `profile_images`, and `w_qual_logger`, `s_qual_lab` and `spatial_history` as regular tables — see [[Database-tables]].
- **Constraints.** `ON DELETE`/`ON UPDATE CASCADE` on the `obsid` foreign keys, and unique indexes on `(obsid, date_time)` for `w_levels_logger`, `w_levels`, `w_flow`, `w_qual_field` and `meteo` — see [[Database-constraints]].
- **The duplicate rule.** 2.0.0 allows one row per observation point per second. Where the source had more, the export keeps the earliest row of each group and drops the rest; that is what the *Duplicate timestamps detected* question warns about. Rows that clash with a unique index or a foreign key in the destination are skipped and counted in the log.

The full description of the dialog, its options and its messages is on [Export to another spatialite database](Export-data#export-to-another-spatialite-database).

## PostgreSQL/PostGIS

Midvatten does not automate PostgreSQL migrations, because the DDL permissions needed vary per deployment. Instead the plugin ships a SQL script that the database owner or an administrator runs once:

```
psql -d <your_db> -f definitions/upgrade_postgresql_ai_test.sql
```

The script lives in the `definitions/` folder of the installed plugin. It is idempotent — running it a second time is safe and changes nothing further — and it is a superset of the older `docs/obsid_cascade_migration_postgresql.sql`, so it is still safe if you have already run that one.

**What it does**

- Installs the `midv_to_instant()` helper function, which parses a `date_time` string to a timestamp and returns NULL instead of raising when the string is malformed. The normalized unique indexes are built on it.
- Adds the tables missing from a 1.x database: `w_logger_series`, `screen` (including the `diam_inner` and `diam_outer` columns), `tem_data`, `profile_images`, `s_qual_lab`, `w_qual_logger`, `spatial_history` and the `zz_screen_plots` data domain.
- Migrates `w_levels_logger`: adds `series_id` and `created_at`, creates one `w_logger_series` row per distinct `obsid` and `source`, links every reading to its series, and drops the old `source` column.
- Retrofits `ON UPDATE CASCADE ON DELETE CASCADE` on the `obsid` foreign keys, and rebuilds the unique indexes on the datetime tables.
- Inserts the data-domain rows 2.0.0 expects (the `pressure` row in `zz_meteoparam`, the default `zz_screen_plots` styles).
- Rewrites the version marker in `about_db` to `Midvatten plugin 2.0.0`, preserving the QGIS and PostGIS parts of the string. This is what makes the old-database message stop.

> **WARNING — data deletion.** Section 12 of the script deletes duplicate rows from `w_levels`, `w_levels_logger`, `comments`, `w_flow`, `meteo`, `w_qual_field` and `w_qual_logger` before the unique indexes can be created. "Duplicate" means two rows whose `date_time` strings parse to the same instant — `2020-01-01 12:00` and `2020-01-01 12:00:00` are the same row to 2.0.0. The **earliest physical row** of each group is kept, matching what the SpatiaLite export does; raw `date_time` values are **not** rewritten; rows with an unparseable `date_time` are left untouched and reported. Review your data before you run the script if you are unsure what it will remove — the WARNING block at the top of the file says the same thing.

**Afterwards**

1. If Midvatten reads a non-default PostgreSQL schema, check that the [[Settings]] dock's **Schema** combo box still points at the schema you upgraded.
2. Reload the layers with **Midvatten ▸ Database management ▸ Load default db-layers to qgis** so the new tables and the `Screens` relation appear.

## Troubleshooting

**The message about an old database is still there.** On SpatiaLite, the most likely cause is that the Settings dock still points at the old file — select the newly exported one. On PostgreSQL, the `about_db` marker is what the plugin reads, so check that the script's last section actually ran (`SELECT description FROM about_db WHERE description LIKE 'This db was created by Midvatten plugin %';` should now name `Midvatten plugin 2.0.0`) and that you ran it against the database you have selected.

**"Database in use" during the export.** Another program — QGIS itself, DB Browser for SQLite, or a second Midvatten instance — has the SpatiaLite file open. Close it and retry. The export also refuses to start while a Midvatten table is loaded in QGIS in edit mode.

**The export stops immediately.** Leaving **Database path:** empty gives *"No destination path specified."*, and choosing a name that already exists gives *"A database with the chosen name already existed. Cancelling..."* — the destination is always created from scratch, so pick a new file name.

**The wrong PostGIS schema was upgraded.** The script acts on the schema `psql` resolves through `search_path`. Set it explicitly (`psql -d <db> -c 'SET search_path TO <schema>'` semantics, or run the script with `PGOPTIONS=--search_path=<schema>`) and make the [[Settings]] dock's **Schema** box match, so the plugin and the script agree on which schema holds the Midvatten tables.

**Rows are missing from the new SpatiaLite file.** Check the log's *"Tables with different number of rows:"* table. Rows are dropped only where they clashed with a unique index or a foreign key — most often duplicate timestamps, or readings whose `obsid` has no `obs_points` row.
