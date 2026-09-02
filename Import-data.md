Midvatten has four importers, all under **Midvatten ▸ Import data to database**. They all write into the tables described in [[Database-tables]], and they all share the same two prerequisites: a database must be selected in the [[Settings]] dock, and any Midvatten layer loaded in QGIS must not be in edit mode (the plugin warns *"Error %s is currently in editing mode"* and asks you to leave that mode first).

Pick the importer by where the data comes from:

| Your data | Use |
|---|---|
| Any table, from a `.csv` file or a loaded QGIS layer | [Import data using general csv format](#import-data-using-general-csv-format) |
| A file straight out of Diver-Office, Levelogger or HOBOware | [Import logger data (DiverOffice / Levelogger / Hobo)](#import-logger-data-diveroffice--levelogger--hobo) |
| A laboratory report in Interlab 4 format | [Import w quality from lab data using interlab4 format](#import-w-quality-from-lab-data-using-interlab4-format) |
| A measurement export from the FieldLogger or FieldForm app | [Import data using FieldLogger format](#import-data-using-fieldlogger-format) |

Every example below uses the [[tutorial dataset|tutorial_data/README]].

**Observation points come first.** Every data table has a foreign key on `obsid` pointing at `obs_points` (or, for `obs_lines`-based geophysics, at `obs_lines`), so import your observation points before anything else. When you import a table whose `obsid` values are not yet in `obs_points`, the plugin asks about each missing value with an **Ignore** / **Ok** / **Skip** / **Cancel** question: *Ok* re-checks the value you typed against the database, *Ignore* takes the value as it stands, *Skip* drops those rows, *Cancel* aborts the import.

**`obs_points` keeps geometry and coordinates in sync by itself.** Database triggers fill `geometry` from `east`/`north` on insert and update, fill `east`/`north` from a geometry that was imported without coordinates, and recalculate the geometry whenever `east` or `north` changes. Import either the coordinate pair or the geometry — you never need both. `obs_lines` has no such trigger; import its `geometry` column directly.

---

### Import data using general csv format
*Menu:* Midvatten ▸ Import data to database ▸ Import data using general csv format · *Toolbar:* no · *Requires:* a database selected in Settings, and `obs_points`, `obs_lines`, `zz_flowtype` not in edit mode if they are loaded

**What it does.** Reads a semicolon- or comma-separated `.csv` file — or the features of the active QGIS layer — and lets you map each file column onto a column of any table in the database. This is the general-purpose importer: it is the only way to get `obs_points`, `stratigraphy`, `screen`, geophysics and other tables into the database, and it is also the fallback for water levels and water quality when the data does not come from one of the specialised formats.

**Steps**

1. **Midvatten ▸ Import data to database ▸ Import data using general csv format**. The **Csv import** window opens with an empty right panel and the **Import to table** combo box greyed out.
2. Click **Load data from file** in the left panel. The **Load data from file** dialog opens.

   ![Load data from file dialog](images/1.9.0/import_csv_load_file.png)

   Click **Browse…** and pick the file — for example `csv/obs_points.csv` from the tutorial data. **Preview:** shows the first five lines decoded with the chosen **Encoding:**; if you see mojibake, change the encoding and watch the preview until the text is right. Leave **First row is a header** checked for a file that has a header row. Click **OK**.

   Instead of a file you can click **Load data from all features from active layer** or **Load data from selected features from active layer** to read the active QGIS layer. Geometries then travel along in an added `geometry` column, and the layer's own CRS is used as the source CRS of that column.
3. Pick the destination in the **Import to table** combo box, which is now enabled. The right panel fills with one row per column of that table.

   ![Csv import dialog](images/1.9.0/import_csv_dialog.png)
4. Check the mapping. Each row is labelled `Column <name> (<type>[, not null][, primary key])`, and its **File column** combo box is pre-filled with the file column of the same name. Set the ones that did not match — the tutorial's `csv/vlf_data.csv`, for instance, has columns `real` and `imag` that you map onto `real_comp` and `imag_comp`.
5. Click **Start import**. The button stays disabled until both a file is loaded and a destination table is chosen.

**Options**

| Control | Meaning | Default |
|---|---|---|
| **Load data from file** | Opens the load dialog (**Browse…**, **Encoding:**, **First row is a header**, **Preview:**) | — |
| **Load data from all features from active layer** | Reads every feature of the active QGIS layer instead of a file | — |
| **Load data from selected features from active layer** | Reads only the selected features of the active layer | — |
| **Import to table** | Destination table. Disabled until data is loaded; every table in the database is listed except the `*_geom` helper tables | empty |
| **Column name** | Read-only label: the database column, its type, and whether it is not null / primary key | — |
| **File column** | The file column feeding that database column; editable, pre-filled with the identically named file column | matching file column |
| **Static value** | Write the string typed in the combo box to this column for every imported row instead of reading it from the file | unchecked |
| **Factor** | Multiply every imported value in this column by a number (numeric columns only, e.g. `0.01` to convert cm to m) | `1` |
| **Ignore not null warning** | Import even though a not-null column has no value. Check this for PostgreSQL `SERIAL PRIMARY KEY` columns | unchecked |
| **Obsid from qgis selection** | On the `obsid` row only: take the obsid from the single feature selected in `obs_points` or `obs_lines` instead of from a file column | unchecked |
| **Logger series metadata (w_logger_series)** | Block of four extra mapping rows shown only for `w_levels_logger` — see below | — |
| **DB browser:** (**Table**, **Column**, **Distinct values**) | Look up the values already used in any table and column, so a static value matches the existing vocabulary instead of introducing a typo | — |
| **Close dialog after import** | Close the window when the import finishes | checked |
| **Start import** | Run the import. Disabled until a file is loaded and a table chosen | disabled |

**Logger series metadata.** When **Import to table** is `w_levels_logger`, a separated block appears at the bottom of the column list with the four editable `w_logger_series` fields — `source`, `instrument`, `description` and `comment`.

![Logger series metadata block for w_levels_logger](images/1.9.0/import_csv_logger_series_block.png)

Map them from file columns, or type a **Static value**. On import, one `w_logger_series` row is created per distinct combination of `obsid` plus those four values, and every `w_levels_logger` row gets the matching `series_id`. Existing series are never reused — each import creates new ones. `comment` exists on both tables, so its series row is deliberately left unmapped; map it only if you mean the series comment rather than the reading comment. A `series_id` column present in the CSV is dropped with the log warning *"Ignoring 'series_id' column from CSV on import to w_levels_logger: cross-database ids do not translate. Use the logger series metadata fields to group rows into new series instead."*

> **Changed in 1.9.0:** the dialog now reveals itself step by step — the table selector moved into the left panel and **Start import** stays disabled until a file is loaded and a destination table is chosen — and the logger series metadata block replaces the `w_levels_logger.source` column that no longer exists.

#### Columns per destination table

Required columns must be mapped (or given a static value, or exempted with **Ignore not null warning**) or the import stops with *"Import error, the column %s must have a value"*. Full descriptions of every column are in [[Database-tables]].

| Table | Required | Also available |
|---|---|---|
| `obs_points` | `obsid` | `name`, `place`, `type`, `length`, `drillstop`, `diam`, `material`, `screen`, `capacity`, `drilldate`, `wmeas_yn`, `wlogg_yn`, `east`, `north`, `ne_accur`, `ne_source`, `h_toc`, `h_tocags`, `h_gs`, `h_accur`, `h_syst`, `h_source`, `source`, `com_onerow`, `com_html`, `geometry` |
| `obs_lines` | `obsid` | `name`, `place`, `type`, `source`, `geometry` |
| `w_levels` | `obsid`, `date_time` | `meas`, `h_toc`, `level_masl`, `comment` |
| `w_levels_logger` | `obsid`, `date_time` | `head_cm`, `temp_degc`, `cond_mscm`, `level_masl`, `comment`; `series_id` is filled from the series metadata block, and `created_at` from the database default |
| `w_flow` | `obsid`, `instrumentid`, `flowtype`, `date_time` | `reading`, `unit`, `comment`. `flowtype` must exist in `zz_flowtype` |
| `w_qual_lab` | `obsid`, `report`, `parameter` | `depth`, `project`, `staff`, `date_time`, `anameth`, `reading_num`, `reading_txt`, `unit`, `comment` |
| `w_qual_field` | `obsid`, `date_time`, `parameter` | `staff`, `instrument`, `reading_num`, `reading_txt`, `unit`, `depth`, `comment`. `unit` is part of the primary key, so give it a value (an empty string is fine) |
| `stratigraphy` | `obsid`, `stratid` | `depthtop`, `depthbot`, `geology`, `geoshort`, `capacity`, `development`, `comment` |
| `meteo` | `obsid`, `instrumentid`, `parameter`, `date_time` | `reading_num`, `reading_txt`, `unit`, `comment`. `parameter` must exist in `zz_meteoparam` |
| `seismic_data` | `obsid` (in `obs_lines`), `length` | `ground`, `bedrock`, `gw_table`, `comment` |
| `vlf_data` | `obsid` (in `obs_lines`), `length` | `real_comp`, `imag_comp`, `comment` |
| `tem_data` | `obsid` (in `obs_lines`), `inversion_name`, `length` | `elevation`, `data_fit`, `doi`, `thickness`, `resistivity`, `comment`; `id` is assigned by the database |
| `screen` | `obsid`, `screenid` | `depthtop`, `depthbot`, `diam_inner`, `diam_outer`, `screenshort`, `screen`, `comment`; `id` is assigned by the database |
| `comments` | `obsid`, `date_time`, `comment`, `staff` | `type` |

**Notes and messages.**

- The column separator is detected from the file; both `,` and `;` are supported, and quoted fields keep their separators. Decimal commas are converted to points for `double` and `real` columns, and leading and trailing whitespace is stripped from every value.
- `date_time` values are normalised; rows whose `date_time` cannot be parsed are dropped and reported as *"%s rows without parsable date_time format skipped during import"*.
- A `geometry` column is read as WKT — `POINT (…)` for `obs_points`, `LINESTRING (…)` for `obs_lines`. When the data comes from a file, the coordinates are assumed to already be in the database CRS; when it comes from the active layer, they are transformed from that layer's CRS. The dialog states this above the column list: *"The geometry column supports WKT ("well known text") of type LINESTRING and the geometries must have a SRID that's supported by database."*
- Importing to `w_qual_lab` cleans `parameter` and `unit` mechanically — extra spaces, line breaks and character variants are removed — and the dialog says so above the column list. Every value that changed is listed in the QGIS **Log Messages Panel** under **Midvatten**; nothing is cleaned silently.
- Without a file loaded, **Start import** raises *"Error, must select a file first!"*; without a table, *"Error, must select a destination table first!"*. Mapping a file column that is not in the file header raises *"Import error, the chosen file column for the column %s did not exist in the file header."*
- **Obsid from qgis selection** needs exactly one selected feature; with any other number the import stops with *"Import error, must select 1 obsid"*.

> **Changed in 1.9.0:** the importer validates the declared column types of the CSV before writing, so a malformed or hostile file can no longer inject code.

**Data written.** Whichever table you chose in **Import to table**, plus `w_logger_series` when the destination is `w_levels_logger` (see [[Database-tables]]).

---

### Import logger data (DiverOffice / Levelogger / Hobo)
*Menu:* Midvatten ▸ Import data to database ▸ Import logger data (DiverOffice / Levelogger / Hobo) · *Toolbar:* no · *Requires:* a database selected in Settings, and `obs_points`, `w_logger_series`, `w_levels_logger` not in edit mode if they are loaded

**What it does.** Reads level-logger files in their native export formats and writes the time series to `w_levels_logger` (or, for barometric files, to `meteo`), creating one `w_logger_series` row per file with the instrument serial number read out of the file. One dialog handles all four formats; picking the format reshapes the dialog and the window title.

**Steps**

1. **Midvatten ▸ Import data to database ▸ Import logger data (DiverOffice / Levelogger / Hobo)**.

   ![Logger import dialog](images/1.9.0/import_logger_dialog.png)
2. Choose the **Logger format:** at the top of the left panel. The right panel describes the chosen format and its destination table, the window title becomes *Logger import — DiverOffice* (or the format you picked), and the format-specific controls appear.

   ![Logger format dropdown](images/1.9.0/import_logger_format_dropdown.png)

   | Format | File types | Reads | Writes to |
   |---|---|---|---|
   | `DiverOffice` | `.csv`, `.mon` | `Date/time` plus at least one of `Water head[cm]`, `Temperature[°C]`, `Level[cm]`, `Conductivity[mS/cm]` | `w_levels_logger` |
   | `DiverOffice Baro` | `.csv`, `.mon` | `Pressure[cmH2O]` and `Temperature[°C]` | `meteo` |
   | `Levelogger` | `.csv` | `Date`, `Time` plus at least one of `LEVEL`, `TEMPERATURE`, `spec. conductivity`; the `LEVEL` unit (cm or m) is read from the row after `LEVEL` | `w_levels_logger` |
   | `Hobo` | `.csv` | A `Plot Title:` first row and a `Date Time, GMT±HH:MM` / `Temp, °C (… LBL: obsid)` header; temperature only, and the obsid comes from the `LBL:` tag | `w_levels_logger` |

   Column names matter for the DiverOffice and Levelogger formats; column order does not. Hovering a format in the dropdown shows the same description as a tooltip, so you can compare formats before choosing.
3. Set the filters and options you need (see the table below). For the tutorial's `logger/OW100_diveroffice.MON`, the defaults are fine.
4. Click **Select files** in the left panel and pick one or more files; the label under the button changes from **No files selected** to *"%d file(s) selected"* and **Start import** and **Export csv** become enabled. Changing the format afterwards clears the selection if the files do not match the new format's extensions.
5. Click **Start import**. A progress dialog reports each stage and stays cancellable throughout.

   ![Logger import progress dialog](images/1.9.0/import_logger_progress.png)
6. Confirm the obsid for each file when asked, then read the result in the QGIS message bar: *"Logger import complete: %s imported, %s skipped or failed."* The per-file detail — imported, no new rows, skipped, parse failure, database failure — is in the **Log Messages Panel**.

**Options**

| Control | Meaning | Default |
|---|---|---|
| **Logger format:** | `DiverOffice`, `DiverOffice Baro`, `Levelogger` or `Hobo` | `DiverOffice` |
| **Import data from:** … **to:** | Only import readings inside this window. Both fields have a calendar popup | `1901-01-01 00:00:00` to `2099-12-31 23:59:59` |
| **Identify and change UTC offset:** | DiverOffice and DiverOffice Baro only. Detects the UTC offset in the file and converts the timestamps to the offset you pick; pre-selected from the database's own time zone. Leave empty to keep the file's timestamps | database time zone |
| **Select target timezone:** | Hobo only. The HOBO header carries its own `GMT±HH:MM`; timestamps are converted to the offset chosen here | `GMT+1` |
| **Skip rows without water level** | DiverOffice and Levelogger only. Skips rows with no value in `Water head[cm]` or `Level[cm]` | checked (hidden and off for Baro and Hobo) |
| **Confirm each logger obsid before import** | Checked: you are asked for the obsid of every file. Unchecked: the location attribute in the file is matched against the obsids in the database, as is and capitalised, and you are asked only when no match is found | checked |
| **Import all data** | Checked: every reading whose timestamp is not already in the database for that obsid is imported. Unchecked: only readings newer than the latest timestamp already stored for that observation point | unchecked |
| **Add source comment (optional)** | Free text stored as `w_logger_series.source` for every series this run creates | empty |
| **Select files** | Opens the file picker, filtered to the formats' extensions | — |
| **Close dialog after import** | Close the window when the import finishes | checked |
| **Start import** | Parse the files and write to the database. Disabled until files are selected | disabled |
| **Export csv** | Run the same parsing and filtering but write the result to a CSV file of your choosing instead of the database — useful for checking what would be imported | disabled |

**Notes and messages.**

- **Serial numbers become instruments.** Each imported water-level series gets a `w_logger_series` row with `obsid`, `instrument` = the serial number read from the file, `description` = the file name, and `source` = the **Add source comment (optional)** text. For a barometric file the serial number is used as `meteo.instrumentid` instead.
- **Barometric files land in `meteo`.** `DiverOffice Baro` is the only format that does not write to `w_levels_logger`: `Pressure[cmH2O]` becomes parameter `pressure` with unit `cmH2O` and `Temperature[°C]` becomes parameter `temp` with unit `°C`. The `pressure` parameter is added to `zz_meteoparam` automatically if it is missing.
- **Time zone conversion failed.** If a file's UTC offset cannot be converted, a Yes/No/Cancel question titled *Time zone conversion failed* explains that the file can still be imported with its timestamps kept as-is, and asks *"Import file anyway?"* Answering No skips that file.
- **Database in use.** If the SpatiaLite file is locked by another program, a *Database in use* dialog offers **Retry** and **Cancel** and explains that another program may be using the database or that a stale journal/WAL file was left next to it. Close the other program and click Retry; Cancel aborts cleanly.
- **Nothing imported.** If no file survives parsing you get *"Import Failure: No files imported"*; if every file was skipped at obsid resolution, *"Warning. All files were skipped, nothing imported!"*; if the files contained only readings already in the database, *"No new data existed in the files. Nothing imported."*
- Adjust the imported series afterwards with **Edit water level logger data** — see [[Edit-data]].

> **Changed in 1.9.0:** DiverOffice, Levelogger and HOBO were three separate dialogs before; they are now this one, with the format dropdown describing each format and its destination table. Parsing and database writes run off the GUI thread, so QGIS stays responsive and the progress dialog's **Cancel** works; the duplicate check is index-friendly, which removes the severe freezes on large tables; a locked database gives the Retry/Cancel dialog instead of a traceback; and serial numbers are stored in `w_logger_series` instead of being lost.

**Data written.** `w_levels_logger.obsid`, `.date_time`, `.head_cm`, `.temp_degc`, `.cond_mscm`, `.series_id`, `.created_at` and `w_logger_series.obsid`, `.source`, `.instrument`, `.description` — except for `DiverOffice Baro`, which writes `meteo.obsid`, `.instrumentid`, `.parameter`, `.date_time`, `.reading_num`, `.unit` and seeds `zz_meteoparam` (see [[Database-tables]]).

---

### Import w quality from lab data using interlab4 format
*Menu:* Midvatten ▸ Import data to database ▸ Import w quality from lab data using interlab4 format · *Toolbar:* no · *Requires:* a database selected in Settings, and `obs_points`, `w_qual_lab` not in edit mode if they are loaded

**What it does.** Reads laboratory reports in the Swedish Interlab 4 exchange format (`.lab`) and imports the analyses into `w_qual_lab` or `s_qual_lab`. The dialog lists one row per report (*lablittera*) so you can choose what to import, and a dedicated assignment dialog connects each sampling site named in the report to an obsid in your database.

**Steps**

1. **Midvatten ▸ Import data to database ▸ Import w quality from lab data using interlab4 format**. The window is titled **Import interlab4 data**.

   ![Interlab4 import dialog](images/1.9.0/import_interlab4_dialog.png)
2. Choose the **Destination table**: `w_qual_lab` for water sample analyses or `s_qual_lab` for soil sample analyses.
3. Click **Select files…** and pick one or more `.lab` files — `lab/interlab4_tutorial.lab` in the tutorial data. The metadata table on the right fills with one row per lablittera, all rows selected, and the label above it counts them: *"Select lablitteras to import (%s rows selected)"*.
4. Narrow the selection if you want. Select rows directly, click a column header to sort, or use **Filter by list…**: choose a **Column header**, paste one value per line, and click **Apply** to select every matching row. **Show only selected rows** hides the rest. Hover a column header to see which database column that metadata field ends up in — `lablittera` → `report`, `projekt` → `project`, `provtagare` → `staff`, `provtagningsdatum` and `provtagningstid` → `date_time`, everything else → `comment`.
5. Click **Start import**. When any report's sampling site cannot be resolved to an obsid, the **Assign obsids** dialog opens.

   ![Assign obsids dialog](images/1.9.0/import_interlab4_assign_obsids.png)

   Rows are grouped by sampling site (*specifik provplats* + *provplatsnamn* + *provtagningsorsak*), with `#lablitteras` showing how many reports each group covers. Type an obsid in the `obsid` column, or select rows and use **Fill with:** + **Fill selection**. Rows already matched from the assignment table are greyed out and hidden until you tick **Show matched rows**. **Search:** filters every column and the counter next to it shows how many rows are visible.
6. Finish with **Apply && import** to import the assigned reports. Rows you marked with **Skip selection** are left out; **Unskip selection** takes that back.

**Options**

| Control | Meaning | Default |
|---|---|---|
| **Destination table**: `w_qual_lab` / `s_qual_lab` | Water sample analyses or soil sample analyses | `w_qual_lab` |
| **Skip imported reports** | When reading files, drop reports whose lablittera is already in the destination table | checked |
| **Select files…** | Choose one or more `.lab` files | — |
| **Close dialog after import** | Close the window when the import finishes | checked |
| **Save datatable to csv** | Also write the parsed analysis table to a csv file in the system temporary folder, for inspection in another application | unchecked |
| **Assign obsid using table** | Remember every (specifik provplats, provplatsnamn) → obsid connection you make in `zz_interlab4_obsid_assignment`, and reuse it on later imports. Only available when that table exists | checked when the table exists |
| **Ignore provtagningsorsak** | Treat the sampling reason as empty. Unchecked, a non-empty *provtagningsorsak* forces the obsid question even for a site the assignment table already knows | unchecked |
| **Start import** | Run the import. Disabled until files are loaded | disabled |
| **Instructions** | Hover for the in-dialog how-to on selecting rows and using the list filter | — |
| **Show only selected rows** | Hide unselected rows in the metadata table | unchecked |
| **Save metadata table to file** | Write the metadata table to a csv file for inspection in another application | — |
| **Filter by list…** | Popup: choose a **Column header**, paste a list of values, **Apply** selects all matching rows, **Close** hides the popup | — |

Controls of the **Assign obsids** dialog:

| Control | Meaning | Default |
|---|---|---|
| **Search:** | Free-text filter over all columns; the counter beside it reads `visible / total` | empty |
| **Show matched rows** | Also show the rows already resolved from the assignment table | unchecked |
| **Fill with:** + **Fill selection** | Write the obsid chosen in the combo box (auto-completing over existing obsids) into every selected row | — |
| **Skip selection** / **Unskip selection** | Mark the selected rows `[skipped]`, or clear that mark. Skipped reports are not imported | — |
| **Reload obsids** | Re-read `obs_points` so obsids created since the dialog opened become available | — |
| **Save draft && close** | Keep what you have filled in and close without importing | — |
| **Apply && import** | Close and import with the assignments as they stand. Refuses while any typed obsid does not exist | — |
| **Cancel** | Abort. With unsaved rows filled in, it first asks *"Discard changes?"* and offers **Discard**, **Save draft** and **Keep editing** | — |

**Notes and messages.**

- **The draft survives.** **Save draft && close** keeps your assignments for as long as QGIS is open, so the normal way to handle an unknown sampling site is: save the draft, create the missing point in `obs_points`, start the import again, click **Reload obsids**, and finish the remaining rows. The dialog is window-modal, so you can also work in the QGIS main window while it is open.
- **Assignments are remembered.** With **Assign obsid using table** on, each connection you make is stored in `zz_interlab4_obsid_assignment` and confirmed with *"Obsid assignments added to table %s."*; the next import matches those sites automatically.
- **Encoding is handled for you.** The `#Tecken=` line of the file is used when present, and a file without one that reads cleanly as UTF-16 — which most lab files are — is taken as UTF-16 without asking. You are only asked *"Give charset used in the file %s"* when neither applies; answering nothing stops the import with *"Charset not given, stopping."*
- **Parse problems arrive as one summary**, not one popup per file: *"%s parsing problem(s) while reading lab files, see log message panel."* with the per-file reasons in the log.
- If every report ends up without an obsid, the import stops with *"Error, no observations remain. No import done."*
- Parameter and unit strings are cleaned mechanically on the way into `w_qual_lab`, exactly as for the general CSV import, and the changed values are listed in the log.

> **Changed in 1.9.0:** the destination table toggle and the bulk **Assign obsids** dialog are new. Obsid assignment used to be one blocking question per report; it now keeps an in-session draft and leaves the QGIS main window usable, so missing observation points can be created and reloaded while you assign. Parsing problems are collected into one summary, and UTF-16 files no longer trigger a charset question.

**Data written.** `w_qual_lab` or `s_qual_lab` — `obsid`, `depth`, `report`, `project`, `staff`, `date_time`, `anameth`, `parameter`, `reading_num`, `reading_txt`, `unit`, `comment` — plus `zz_interlab4_obsid_assignment` when **Assign obsid using table** is on (see [[Database-tables]]).

---

### Import data using FieldLogger format
*Menu:* Midvatten ▸ Import data to database ▸ Import data using FieldLogger format · *Toolbar:* no · *Requires:* a database selected in Settings, and `obs_points`, `w_qual_field`, `w_levels`, `w_flow`, `comments` not in edit mode if they are loaded

**What it does.** Reads a measurement export from the FieldLogger or FieldForm app and distributes it over several tables: you decide, per measured parameter, which table it belongs in. The file layout is `Location;Date;Time;Type;Value`, one measurement per row; `Location` is a sublocation path such as `PW1001.wqual`, whose first dot-separated part is the obsid. FieldForm files carry that header row and are recognised by it; a plain FieldLogger export without a header is read positionally in the same order. Both `;` and `,` work as separators, and UTF-8 and cp1252 files are both read.

**Steps**

1. **Midvatten ▸ Import data to database ▸ Import data using FieldLogger format**. The file picker opens first — choose one or more `.csv` files, for example `fieldlogger/fieldlogger_tutorial.csv`. Cancelling here closes the window again.

   ![Fieldlogger import dialog](images/1.9.0/import_fieldlogger_dialog.png)
2. Pick **Staff who did the measurement** from the combo box; the import refuses to run without it (*"Import error, staff not given"*).
3. Adjust **Shift dates, supported format ex. "-1 hours":** if the app's clock was off, for example to correct for daylight saving. The value is a number and a step length — `microseconds`, `milliseconds`, `seconds`, `minutes`, `hours`, `days` or `weeks`.
4. Set **Import data from:** … **to:** and click **Filter dates** to restrict the period and refresh the rest of the dialog with what is left.
5. Under **Select sublocations to import:** select the sublocations you want (all are selected initially; click a column header to sort).
6. Under **Specify import methods for input fields**, give each measured parameter an import method. Click **Update input fields** to rebuild the list from the observations that survive the date and sublocation filters.

   | Import method | Extra controls | Destination |
   |---|---|---|
   | *(empty)* | — | the parameter is not imported |
   | `comments` | — | `comments`; the value becomes the comment text. A comment sharing an obsid and timestamp with another measurement is attached to that measurement's row instead |
   | `w_levels` | **Value column:** (`meas` or `level_masl`) and **Calculate level_masl from meas and h_toc** | `w_levels` |
   | `w_flow` | **Flowtype:** and **Unit:** combo boxes; the unit list follows the chosen flowtype | `w_flow` |
   | `w_qual_field_depth` | — | not a table of its own: this parameter's value becomes the `depth` of the other measurements sharing its sublocation and timestamp |
   | `w_qual_field` | **Parameter:**, **Unit:** and **Instrument:** combo boxes | `w_qual_field` |
7. Click **Start import**. You are asked to confirm or correct each obsid that does not exist in `obs_points`, and then each `w_flow` instrument id (prefilled with the last one used for that obsid and flowtype).

**Options**

| Control | Meaning | Default |
|---|---|---|
| **Staff who did the measurement** | Editable list of known staff; stored as `staff` on every imported row | empty |
| **Shift dates, supported format ex. "-1 hours":** | Shift every timestamp by `<step> <step length>` | `0 hours` |
| **Import data from:** … **to:** | Period to import | `1901-01-01 00:00:00` to `2099-12-31 23:59:59` |
| **Filter dates** | Apply the period and rebuild the sublocation list and input fields | — |
| **Select sublocations to import:** | Table of sublocations; only the selected ones are imported | all selected |
| **Update input fields** | Rebuild the input-field list from the observations left after the date and sublocation filters | — |
| *(per parameter)* import method | `comments`, `w_levels`, `w_flow`, `w_qual_field_depth`, `w_qual_field` or empty | empty |
| **Value column:** | `w_levels`: whether the value is `meas` (depth to water) or `level_masl` | `meas` |
| **Calculate level_masl from meas and h_toc** | `w_levels` with **Value column:** `meas`: compute `level_masl` as `h_toc - meas` for every obsid whose `obs_points.h_toc` is not NULL, and store `h_toc` alongside | checked |
| **Flowtype:** / **Unit:** | `w_flow`: the flow type (from `zz_flowtype`) and its unit | first entry |
| **Parameter:** / **Unit:** / **Instrument:** | `w_qual_field`: the stored parameter name, unit and instrument. Unit and instrument lists are sorted with the chosen staff's most recent values first | from existing data |
| **Save settings** | Remember the per-parameter import methods and their settings for the next import | — |
| **Clear settings** | Forget all stored parameter settings — press **Save settings** to undo. Confirmed with *"Settings cleared."* | — |
| **Close dialog after import** | Close the window when the import finishes | checked |
| **Start import** | Run the import | — |

**Notes and messages.**

- Settings are saved automatically when you press **Start import**, so a repeated import of the same kind of file needs no re-configuration.
- Decimal commas in values are converted to points, and duplicate rows in the input files are removed before anything else happens.
- With no import method chosen for any parameter, the import stops with *"Must choose at least one parameter import method"*; if the filters leave nothing, *"No observations left to import after filtering"*; if every obsid was skipped at the obsid question, *"No observations returned from obsid verification. Were all skipped?"*
- `w_flow` needs both a flowtype and a unit — otherwise *"Import error, flowtype not given"* or *"Import error, unit not given"*.
- The matching export direction is **Export to FieldLogger or FieldForm format**, see [[Export-data]].

> **Changed in 1.9.0:** FieldForm files are supported alongside FieldLogger, cancelling the file dialog no longer leaves an empty import window behind, and the "wrapped C/C++ object … has been deleted" errors are gone.

**Data written.** Depending on the import methods chosen: `w_levels.obsid`, `.date_time`, `.meas`, `.h_toc`, `.level_masl`, `.comment`; `w_flow.obsid`, `.instrumentid`, `.flowtype`, `.date_time`, `.reading`, `.unit`, `.comment`; `w_qual_field.obsid`, `.staff`, `.date_time`, `.instrument`, `.parameter`, `.reading_num`, `.reading_txt`, `.unit`, `.depth`, `.comment`; `comments.obsid`, `.date_time`, `.comment`, `.staff` (see [[Database-tables]]).
