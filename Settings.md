The Settings dock is where you pick the database Midvatten works against, and where you configure per-plot and per-report defaults. Open it with:

- **F6** (the only Midvatten keyboard shortcut), or
- **Midvatten → Midvatten Settings**

![Settings dock, DB tab](images/1.9.0/settings_dock_db.png)

Settings are stored as entries in the QGIS project file, not in a separate config file. This means each `.qgz`/`.qgs` project remembers its own database path, table/column choices and plot options; opening a different project (or a blank one) starts from empty settings until you pick a database again.

## DB tab

**Database type**: `spatialite` or `postgis`.

- **spatialite**: **Select db** — a path field plus a **Select db** button that opens a file picker for a `.sqlite` database.
- **postgis**: **Connections** — a combo box of the PostGIS connections known to QGIS (create these first under **Layer → Add Layer → Add PostGIS Layers…**); **Schema** — an editable combo box populated from the chosen connection. This is where you pick which PostgreSQL schema (e.g. `public`, or a custom schema created by [[Database-management]]) Midvatten reads and writes.

Once a valid database is selected, the table/column combo boxes on the other tabs fill in from that database.

## TSplot tab

Defaults for **Time series plot** (see [[Plots]]).

![Settings dock, TSplot tab](images/1.9.0/settings_dock_tsplot.png)

| Control | Meaning |
|---|---|
| **Table:** | Source table for the time series (`list_of_tables`) |
| **Column:** | Value column to plot from that table (`list_of_columns`) |
| **Dot markers on line** | Draw a marker dot at every data point |
| **Step-plot** | Draw the line as a step plot instead of a straight-line interpolation |

The label between the two combo boxes reports table status (e.g. whether the selected table exists and has usable columns).

## XYplot tab

Defaults for the **Scatter plot** feature (see [[Plots]]).

| Control | Meaning |
|---|---|
| **Table:** | Source table (`list_of_tables_2`) |
| **x-column:** | Column for the x-axis |
| **y1-column:**, **y2-column:**, **y3-column:** | Up to three columns to plot against x, each on its own y-series |
| **Dot markers on lines** | Draw a marker dot at every data point |

## WQual report tab

Defaults for the water quality table report, in the Reports submenu.

| Control | Meaning |
|---|---|
| **Table:** | Water-quality table to report from |
| **Parameter name:** | Column holding the parameter name |
| **Analysis value:** | Column holding the measured value |
| **Unique date_time format** | Date/time format used when values must be disambiguated by timestamp |
| **Unit column (empty if none):** | Column holding the unit, if the table has one |
| **Column for additional sorting:** | Extra column to sort report rows by |

## Piper tab

Defaults for **Piper diagram** (see [[Plots]]). Assumes water quality data lives in a table such as `w_qual_lab`, with parameter values given in mg/l.

![Settings dock, Piper tab](images/1.9.0/settings_dock_piper.png)

| Control | Meaning |
|---|---|
| **Ca, Calcium parameter:** | Parameter name for calcium |
| **Mg, Magnesium parameter:** | Parameter name for magnesium |
| **Na, Natrium parameter:** | Parameter name for sodium |
| **K, Potassium parameter:** | Parameter name for potassium |
| **Cl, Chloride parameter:** | Parameter name for chloride |
| **HCO3, Alcalinity parameter:** | Parameter name for alkalinity/bicarbonate |
| **SO4, Sulfate parameter:** | Parameter name for sulfate |
| **Markers unique for:** | Column used to give each observation point (or other grouping) its own marker in the diagram |

The parameter names selected above must match the parameter names actually stored in your water-quality table exactly.

## Reset settings

**Midvatten → Utilities → Reset settings** clears all Midvatten entries from the current QGIS project — the database selection and every plot/report setting on this dock revert to empty. It does not touch the database itself. Use this if you move a database file, switch projects, or run into stale-path errors after renaming things.
