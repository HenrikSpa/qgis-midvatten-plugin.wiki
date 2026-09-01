# 6. Database management

---

## Create a new database

### SpatiaLite (SQLite)

1. **Midvatten → Database Management → Create a new empty Midvatten DB**
2. Select locale (language for default data domain entries)
3. Select coordinate reference system (CRS)
4. Set the file path and name for the new `.sqlite` database file
5. Click OK — a new database is created with the full Midvatten 1.9.0 schema

### PostgreSQL / PostGIS

Populates an existing PostgreSQL database with the Midvatten schema.

**Notes:**
- Credentials (username/password) are managed by QGIS DB Manager — not stored by the plugin.
- The PostGIS extension is created automatically if it does not already exist.
- Vacuum uses `VACUUM ANALYZE` for PostGIS.
- Backup is not provided for PostGIS — handle backups outside the plugin (e.g. `pg_dump`, or use the Export to CSV feature).

**Configurable database schema** — When populating a PostGIS database, you can specify a custom schema (e.g. `midvatten` instead of `public`). This allows multiple Midvatten projects to share the same PostgreSQL server without table name conflicts.

**Prerequisites:** A PostgreSQL server with a database created. Users and permissions must be configured in advance.

**Steps:**
1. **QGIS → Layer → Add Layer → Add PostGIS Layers...** — create a new connection and test it.
2. In **Midvatten Settings (F6)**, click **DB**, select **Database type: PostGIS**, and choose your connection.
3. **Midvatten → Database Management → Populate a PostGIS database to a new Midvatten project DB**
4. Enter the schema name if not using `public`.
5. Select locale and CRS.
6. Click OK.

## Backup the database

It is highly recommended that you backup your database file regularly. You may use a predefined plugin feature for this purpose:  
_Midvatten - Database management - Backup database_  
This feature will create a zipped copy of the database, with date and time stamp, in the same folder as the original database. 

## Vacuuming the database

If you for some reason have deleted big amounts of data from the database, or if you have performed a number of data imports without vacuuming, it is recommended to perform av vacuum of the database to reduce size on disk. You may use the predefined plugin feature:  
_Midvatten - Database management - Vacuum the database_  
This will defragment the file, reducing the size on disk.
(Vacuuming is highly recommended, and per default performed, after each one of the import functions since these import functions keeps temporary data in the database which is deleted afterwards - hence causing a possible need for vacuuming.)

## Migrating from an older database

### Manual upgrade (Spatialite)

* Use the function [export to another spatialite db](Export-data#export-data-from-your-database-into-a-new-spatialite-database)
* Don't select any obsids to export all to new database.

### Upgrade PostGIS database

* Create a new PostGIS database and fill with Midvatten plugin tables using [populate PostGIS database](Database-management#populate-a-postgis-database-to-a-new-midvatten-project-db)
* Load tables from the old database to the QGIS project using QGIS3 Layer/Add Layer/Add PostGIS layers.
* Import one layer at the time using [general csv import, load from active layer](Import-data#load-data-from-allselected-features-from-active-layer),
starting with zz_* tables and obs_points and obs_lines and then all other tables.

## Migrate database between Spatialite and PostGIS

* Create the target database as a PostGIS or Spatialite database.
* Load tables from the old database to the QGIS project using QGIS3 Layer/Add Layer/Add XXXX layers. (where xxxx is Spatialite or PostGIS depending on the source database)
* Import one layer at the time using [general csv import, load from active layer](Import-data#load-data-from-allselected-features-from-active-layer),
starting with zz_* tables and obs_points and obs_lines and then all other tables.

## Add view_obs_points as workaround for qgis bug #20633

(introduced in version 1.6.0)

* There have been some issues with the compability between QGIS and Midvatten databases (see bug reports [#20633](https://issues.qgis.org/issues/20633) and [#21447](https://issues.qgis.org/issues/21447)).
* This function is a work around that creates two editable views, view_obs_points and view_obs_lines, that replaces tables obs_points and obs_lines in QGIS layer list.
* The views are still named obs_points and obs_lines in the list and works just like the original tables in every way except that they have a rowid column in the attribute table. 
* These views might not work with very old databases. If the database is old, it might be a good idea to update it
see [Upgrade Spatialite database](Database-management#upgrade-spatialite-database)
