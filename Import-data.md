# 2. Import data

## obs_points and obs_lines triggers

The database contains triggers for `obs_points` that keep geometries and the `east`/`north` fields in sync:

- Importing an obsid without `east`, `north`, or geometry creates the obsid with these columns as NULL.
- Importing obsids with `east` and `north` automatically calculates the geometry.
- Moving an obsid geometry automatically updates `east` and `north`.
- Updating `east` or `north` automatically recalculates the geometry.

---

## Import data using general CSV format

**Midvatten → Import data → Import data using general csv format**

Imports CSV files or QGIS vector layers into any database table.

> **Figure needed** — `images/import_csv_v2.png`
> _Show the general CSV import dialog with a file loaded, column mapping configured (left column = file column, right column = database column), and the Static value checkbox visible._

![General CSV import](images/import_csv.png)

### Input sources

| Source | Description |
|---|---|
| **Load data from file** | Import a `.csv` file directly |
| **Load data from all features from active layer** | Import all features from the currently active QGIS vector layer |
| **Load data from selected features from active layer** | Import only the currently selected features from the active layer |

### CSV file requirements

- Decimal separator: `.` or `,` (automatically converted to `.` on import)
- Column separator: auto-detected from the first row (semicolon `;` takes precedence over comma `,` if present more often)
- Header row recommended (makes separator detection more reliable)
- Column names and values must not contain the column separator character

Recommended format: UTF-8, semicolon-separated, with a header row.

### Column mapping

The left panel shows source columns from the file or layer. The right panel shows database columns. Drag or select to map source columns to database columns.

**Static value**: Check this box to write a fixed string to a database column for all imported rows instead of mapping from the file. Useful for setting a constant `parameter`, `unit`, `comment`, or `flowtype` across the entire import.

**Factor**: Multiply imported numeric values by a factor (e.g. for unit conversion from cm to m, use factor `0.01`).

A **database browser** in the left panel lets you look up existing values in the target table to avoid typos in controlled-vocabulary columns.

---

## Import logger data (DiverOffice / Levelogger / HOBO)

**Midvatten → Import data → Import logger data**

DiverOffice, Levelogger, and HOBO files are imported through a single unified dialog. See the dedicated page:

**[[Logger Import howto →|Import-logger-data]]**

---

## Import water quality from lab data using Interlab4 format

**Midvatten → Import data → Import w quality from lab data**

Imports laboratory water quality data in [Interlab4 format](http://www.svensktvatten.se/globalassets/dricksvatten/riskanalys-och-provtagning/interlab-4-0.pdf).

> **Figure needed** — `images/interlab4_import_v2.png`
> _Show the Interlab4 import dialog with the file list, the destination toggle (w_qual_lab / s_qual_lab radio buttons), and the "Bulk assign obsids" button visible._

![Interlab4 import](images/interlab4_import_2019-11-28.png)

### Steps

1. **Select files** — click the file browser and select one or more Interlab4 `.txt` files.
2. **Choose destination table** — toggle between `w_qual_lab` (default) and `s_qual_lab`.
3. **Assign obsids** — for each report in the file list, assign the obsid:
   - **Manual**: click a report row and type the obsid
   - **Bulk assignment dialog**: click **Assign obsids** to open the bulk dialog. Use **Search**, **Fill**, **Skip**, and **Sort** to efficiently assign obsids across many reports at once.
4. **Import** — click **Import selected** to import.

> **Figure needed** — `images/interlab4_bulk_obsid.png`
> _Show the bulk obsid assignment dialog with the search field at the top, a table of reports with their assigned obsids, and the Fill/Skip/Sort buttons visible._

**Save metadata table to file**: Extracts metadata from the Interlab4 file to a text file for inspection before import.

---

## Import data using FieldLogger / FieldForm format

**Midvatten → Import data → Import data using FieldLogger format**

Imports field measurements from the [FieldLogger](https://play.google.com/store/apps/details?id=nl.artesia.fieldlogger) or FieldForm Android/iOS app.

> **Figure needed** — `images/import_fieldlogger_v2.png`
> _Show the FieldLogger import dialog with a file loaded, staff initials entered, a date range set, and some sublocations checked._

![FieldLogger import](images/import_fieldlogger.png)

### Steps

1. **Midvatten → Import data → Import data using FieldLogger format**
2. Select the export file from the FieldLogger/FieldForm app.
3. In the import dialog:
   1. Select or enter the staff member's initials.
   2. Shift dates if needed (e.g. to compensate for daylight savings time).
   3. Set the import period — observations outside this period are excluded.
   4. Select the sublocations to import (click column headers to sort).
   5. Click **Update input fields**.
4. Review the data and click **Import**.
