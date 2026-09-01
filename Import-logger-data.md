# 2c. Logger Import (DiverOffice / Levelogger / HOBO)

**Midvatten → Import data → Import logger data**

All logger file formats are imported through a single unified dialog. The instrument serial number is automatically extracted from the file and stored in the `w_logger_series` table alongside the time series data.

> **Figure needed** — `images/logger_import_dialog_v2.png`
> _Show the Logger Import dialog with the format dropdown open, displaying the four options: DiverOffice, DiverOffice Baro, Levelogger, HOBO. A file should be selected. The left panel with Select files / Start import buttons should be visible._

---

## Supported formats

| Format | Instruments | Notes |
|---|---|---|
| **DiverOffice** | Van Essen Diver loggers | CSV or MON files; water level, temperature, conductivity |
| **DiverOffice Baro** | Van Essen Baro-Diver | Barometric pressure; imported to `meteo` table |
| **Levelogger** | Solinst Levelogger | CSV from Levelogger Data Wizard |
| **HOBO** | Onset HOBO loggers | UTF-8 CSV from HOBOware |

---

## Step-by-step

### 1. Open the dialog

**Midvatten → Import data → Import logger data**

### 2. Select a format

Use the **Logger format** dropdown at the top to select the format matching your files. A format description below the dropdown shows the expected file structure and required columns.

### 3. Set optional filters

| Setting | Description |
|---|---|
| **From date / To date** | Only import rows within this date range. Leave empty to import all. |
| **UTC offset** (DiverOffice / DiverOffice Baro) | Timezone of the timestamps in the file. Select the appropriate UTC offset so times are stored correctly. |
| **Skip rows without water level** | Skip rows where the water level column is empty (default: checked). |

### 4. Select files

Click **Select files** in the left panel and choose one or more logger files. Multiple files can be imported in a single operation. The status shows how many files are selected.

### 5. Configure obsid assignment

| Setting | Description |
|---|---|
| **Confirm each logger obsid before import** | When checked (default), you are prompted to confirm or enter the obsid for each file. When unchecked, the plugin tries to match the location attribute from the file against existing obsids in the database (case-insensitive); you are prompted only if no match is found. |

### 6. Configure import strategy

| Setting | Description |
|---|---|
| **Import all data** | When unchecked (default), only data newer than the latest timestamp in the database for that obsid is imported. When checked, any data not exactly matching an existing datetime is imported. |

### 7. Add a source comment (optional)

Enter a free-text source description in the **Add source comment** field. This is stored in `w_logger_series` for all imported series.

### 8. Start the import

Click **Start import**. You will be prompted to confirm or assign an obsid for each file (depending on the obsid assignment setting from step 5).

To inspect the parsed data before importing, click **Export csv** instead — this exports the parsed rows to a CSV file without writing to the database.

---

## DiverOffice Baro import

Barometric pressure files from a Baro-Diver are imported to the **`meteo`** table rather than `w_levels_logger`. Select **DiverOffice Baro** as the format. The instrument serial number is used as the `instrumentid` in `meteo`.

---

## w_logger_series table

Every imported logger series creates or updates a row in `w_logger_series`:

| Column | Content |
|---|---|
| `obsid` | Observation point identifier |
| `instrumentid` | Instrument serial number (extracted from file) |
| `source` | Source comment entered during import (optional) |

The `w_logger_series` table links each time series in `w_levels_logger` to its origin instrument. This replaces the old `source` column that was stored directly in `w_levels_logger` in v1.x.

---

## Troubleshooting

**"No match found for obsid"** — The location name in the file does not match any obsid in the database. Enter the correct obsid when prompted, or add the observation point to the database first.

**Data not appearing after import** — Check the QGIS Log Messages Panel for import errors. Also verify that the import date range filter is not excluding your data.

**Duplicate timestamps** — With **Import all data** unchecked (default), rows with timestamps already in the database are skipped. Check this if data seems to be missing.
