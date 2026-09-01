# 3. Export data

**Midvatten → Export data from database**

> **Figure needed** — `images/export_menu_v2.png`
> _Show the Midvatten menu expanded to the "Export data from database" submenu, showing the three export options._

---

## Export data from your database into a set of CSV files

**Midvatten → Export data from database → Export to a set of csv files**

Exports all data for selected observation points and lines to a folder of CSV files.

### Steps

1. In the **obs_points** layer, select the observation points to export. Also select lines in **obs_lines** if needed.
2. **Midvatten → Export data from database → Export to a set of csv files**
3. In the file dialog, select a destination folder.

### Result

- One CSV file is created per database table that contains data for the selected objects.
- Files use UTF-8 encoding and semicolon (`;`) as the field separator.
- The `obs_points` and `obs_lines` CSV files do **not** include geometry columns — they include `east` and `north` coordinate columns instead. Ensure these are up to date before exporting (see **Calculate w level** or manually verify).
- Existing files in the destination folder are silently overwritten.

---

## Export data from your database into a new SpatiaLite database

**Midvatten → Export data from database → Export to another spatialite db**

Creates a new SpatiaLite database containing all data for the selected observation points and lines. This includes a progress dialog and automatic migration of legacy logger metadata.

### Steps

1. Select observation points in **obs_points** (and lines in **obs_lines** if needed).
2. **Midvatten → Export data from database → Export to another spatialite db**
3. A **duplicate timestamp check** runs first — if any tables contain duplicate datetime values for the same obsid, a warning is shown before proceeding.
4. Select the coordinate reference system (CRS) for the new database.
5. Set the file path and name for the new `.sqlite` file.
6. A progress dialog shows the export status.

> **Figure needed** — `images/export_spatialite_progress_v2.png`
> _Show the export progress dialog during a SpatiaLite export, with a progress bar and a status message visible._

### Result

- A new SpatiaLite database is created with the full Midvatten 1.9.0 schema.
- All data for the selected objects is transferred.
- Geometries and `east`/`north` columns in `obs_points` are transformed to the chosen CRS.
- Logger metadata is automatically migrated — if the source database has the old `source` column in `w_levels_logger`, it is migrated to the new `w_logger_series` table in the destination.
- A summary of differences between the source and destination database is written to the **QGIS Log Messages Panel**. Review this to confirm all data was transferred correctly.

---

## Export data from your database into FieldLogger / FieldForm format

**Midvatten → Export data from database → Export to FieldLogger or FieldForm format**

Creates an input file for the [FieldLogger](https://play.google.com/store/apps/details?id=nl.artesia.fieldlogger) or FieldForm Android/iOS apps, defining which observation points (locations) to visit and which parameters to measure.

> **Figure needed** — `images/export_fieldlogger_setup_v2.png`
> _Show the Export to FieldLogger Format dialog with the Export format toggle (FieldLogger/FieldForm), some input fields defined in the left panel, and obsids listed in the Locations box on the right._

### Concepts

- **Location**: an observation point (obsid) shown on the FieldLogger map.
- **Sub-location**: a named group of input fields within a location (e.g. "water_level", "water_quality").
- **Input field**: a parameter + unit combination the field staff will measure (e.g. `depth_to_water.m`).
- **Location suffix**: appended to the obsid name — use this when the same obsid exists in multiple project databases to avoid mixups in the app.

### Steps

1. **Midvatten → Export data from database → Export to FieldLogger or FieldForm format**
2. Choose **FieldLogger** or **FieldForm** as the export format.
3. _(First time only)_ Click **Create Input Fields** to define parameters:
   1. Use **Browse for parameter** and **Browse for unit** to build an input field name (`parameter.unit`).
   2. Set the input type: `text` for comments, `numberDecimal|numberSigned` for measurements.
   3. Add a hint for field staff (optional).
   4. Click **Add input field**.
4. Copy input fields from the **Input Fields** dialog into the **Input fields** box for each group using Ctrl+C / Ctrl+V.
5. Set a sub-location suffix if you need multiple groups per location.
6. Set a location suffix if the same obsids appear in multiple project databases.
7. Click **More Fields and Locations** to add additional groups.
8. Select obsids in the **obs_points** layer and click **Paste obs_points selection** to populate the **Locations** box.
9. Click **Export** to generate the file.

> **Figure needed** — `images/export_fieldlogger_input_fields_v2.png`
> _Show the Create Input Fields sub-dialog with a parameter (e.g. "depth_to_water"), unit ("m"), input type dropdown, and hint field filled in._

### Example result in the FieldLogger app

![FieldLogger 3 locations example](images/export_fieldlogger_3_locations.png)

![FieldLogger sub-location groups](images/export_fieldlogger_sublocation_groups.png)

### Notes

- Test the exported file by importing it into FieldLogger before going into the field.
- The app crashes if `lat` or `lon` are `None` — ensure all selected observation points have valid coordinates.
- Suggested group structure: one group per data type (`w_levels`, `w_flow`, `comments`, `w_qual_field`) so field staff know when to take water samples versus making measurements only.
- Settings are saved in the QGIS project file when you click **Save settings** or **Export** and then save the project.
