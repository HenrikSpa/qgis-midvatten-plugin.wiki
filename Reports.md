Midvatten has four report tools, all under **Midvatten ▸ Reports**. Each one writes an HTML file and hands it to your web browser — there is no report window inside QGIS. From the browser you can print the report, save it to PDF, or copy the tables into a word processor.

| You want to | Use |
|---|---|
| A one-page fact sheet per borehole: metadata, stratigraphy, comments and water level statistics | [General drill report](#general-drill-report) |
| The same, but with the columns, headers, widths and decimal separator you choose | [Custom drill report](#custom-drill-report) |
| One table per observation point, one column per sampling date, one row per parameter | [Water quality table](#water-quality-table) |
| A compact water quality table across many points, with aggregation and a chosen layout | [Compact water quality reports](#compact-water-quality-reports) |

Every example below uses the [[tutorial dataset|tutorial_data/README]]; the tables the reports read are described in [[Database-tables]].

> **Changed in 1.9.0:** every text value written into a report is HTML-escaped, so data containing `<`, `>`, `&` or quotes can no longer break the page or inject markup. The one deliberate exception is `obs_points.com_html`, which the schema defines as rich text in HTML and which is therefore still written through as markup. Reports are also written to a fresh private temporary folder per run instead of a fixed shared path, and the folder is swept when QGIS exits.

**Where reports end up.** Each report is written to a new private temporary directory and opened with your system's default handler for HTML files. The file stays readable for as long as the QGIS session lasts, so the browser tab keeps working; if you want to keep a report, save it from the browser.

Plots (time series, sections, Piper diagrams) live on their own page: [[Plots]].

---

### General drill report
*Menu:* Midvatten ▸ Reports ▸ General drill report · *Toolbar:* yes · *Requires:* a database selected in Settings; a feature selection in the active layer; `obs_points`, `w_levels` and `w_qual_lab` not in edit mode if they are loaded

**What it does.** Writes a fixed one-page-per-borehole report with four quadrants — **General information**, **Stratigraphy**, **Comments** and **Water levels** — headed by the obsid, a schematic of the elevation references, and the Midvatten logo. Nothing is configurable; if you need different columns, use the [Custom drill report](#custom-drill-report) instead.

**Steps**

1. Make `obs_points` (or a view over it) the active layer.
2. Select the boreholes you want. In the tutorial data, `Pz0917`.
3. **Midvatten ▸ Reports ▸ General drill report**, or the toolbar button.
4. The report opens in your web browser.

![General drill report for Pz0917](images/1.9.0/reports_drill_report.png)

**What each quadrant holds**

| Quadrant | Content |
|---|---|
| **General information** | `obs_points` metadata, one row per attribute: original name, obs type, depth, top of casing, ground surface level, elevation accuracy, eastern and northern coordinate (with the CRS name and EPSG code), position accuracy, material, inner diameter, drill stop, capacity, place, reference, source for position and source for elevation |
| **Stratigraphy** | One row per `stratigraphy` layer: level (m b gs), geology full text, geology short, capacity, development and comment |
| **Comments** | `obs_points.com_onerow` followed by `obs_points.com_html` |
| **Water levels** | Number of water level measurements, and the highest, median and lowest measured level — taken from `w_levels.level_masl` when it is filled in, otherwise from `w_levels.meas` (the report says which, *m above sea level* or *m below toc*) |

**Notes and messages.**

- Selecting several boreholes gives **one** report containing all of them, in obsid order, not one browser tab per borehole. The report title lists every obsid.
- While the report is being written a progress dialog says *"Generating report…"* with a **Cancel** button. Cancelling stops after the borehole in progress, and the partial report is still opened.

  > **Changed in 1.9.0:** the progress dialog with a working **Cancel** is new. Before, a large selection simply froze QGIS.
- Selection is checked before the tool starts. With nothing selected the message bar says *"Error, select at least one object in the qgis layer!"* and *"Error, you have to select some features!"*; if the active layer has no `obsid` field, *"Select a layer that has a 'obsid' field first."*; with no layer active at all, *"Error, you have to select a relevant layer!"*.
- If the tool is reached with an empty obsid list anyway it says *"Select at least one object in the layer first."*
- The report is bilingual: with QGIS running in Swedish you get the Swedish labels and column set, otherwise the English ones.

**Data written.** None to the database — the tool only reads `obs_points`, `stratigraphy` and `w_levels` (see [[Database-tables]]) and writes one HTML file to a temporary folder.

---

### Custom drill report
*Menu:* Midvatten ▸ Reports ▸ Custom drill report · *Toolbar:* no · *Requires:* a database selected in Settings; `obs_points`, `w_levels` and `w_qual_lab` not in edit mode if they are loaded

**What it does.** The same kind of borehole report, but you decide what goes in it: which `obs_points` attributes appear in the top-left and top-right tables, which `stratigraphy` columns appear below them, what the headers say, how wide the columns are, how many decimals each number keeps and which decimal separator is used. Settings are stored with the QGIS project, so a project reopens with your layout.

The window is titled **Custom general report**.

**Steps**

1. Make `obs_points` the active layer and select the boreholes.
2. **Midvatten ▸ Reports ▸ Custom drill report**. The settings window opens.

![Custom drill report settings](images/1.9.0/reports_custom_drill_dialog.png)

3. Edit the three column lists — one attribute per line. Append `;n` to an attribute to round it to *n* decimals, for example `east;2`.
4. Click **Ok**. The report opens in your web browser.

**Options**

| Control | Meaning | Default |
|---|---|---|
| **Top left metadata table (usually general metadata)** ▸ *(list)* | `obs_points` columns for the top-left table, one per line, in the order they are to appear. Any column except the geometry | `type`, `h_tocags`, `material`, `diam`, `drillstop`, `screen`, `drilldate` |
| **Top left …** ▸ **Header** | Heading above that table. Leave blank to skip the heading | `General information` |
| **Top left …** ▸ **Column widths** | The two column widths as `label;value`. An integer is pixels, a `%` suffix is a percentage, a `*` suffix is a relative width (`1*;2*` makes the second column twice the first) | `2*;3*` |
| **Top right metadata table (usually geological metadata)** ▸ *(list)* | `obs_points` columns for the top-right table, same rules. Including `east` or `north` adds an **XY Reference system** row naming the CRS and its EPSG code | `east`, `north`, `ne_accur`, `ne_source`, `h_source`, `h_toc`, `h_accur` |
| **Top right …** ▸ **Header** | Heading above that table | `Geographical information` |
| **Top right …** ▸ **Column widths** | As above | `2*;3*` |
| **Stratigraphy columns** ▸ *(list)* | `stratigraphy` columns, one per line: `stratid`, `depth`, `depthtop`, `depthbot`, `geology`, `geoshort`, `capacity`, `development`, `comment`. The keyword `depth` prints `depthtop - depthbot` as one column. `obsid` cannot be used. Append `;width` to set a column width, same width rules as above | `depth`, `geology`, `geoshort`, `capacity`, `development`, `comment` |
| **Stratigraphy columns** ▸ **Header** | Heading above the stratigraphy table | `Stratigraphy` |
| **Comments** | Write `obs_points.com_onerow` and `com_html` below the stratigraphy table | checked |
| **Comments** ▸ **Header** | Heading above the comments | `Comment` |
| **Obsid header in table (else between tables)** | Checked: the obsid goes in a cell at the top of the table. Unchecked: it is written above the table | checked |
| **Skip empty attributes** | Only write metadata rows whose value is neither empty nor the string `NULL` | unchecked |
| **Extra row between obsids** | Write the literal text `empty_row_between_obsids` after each borehole's table. Search-and-replace it away in your editor — a workaround for pasting the tables into LibreOffice Writer | unchecked |
| **Decimal separator** | Character written instead of `.` in every number | `.` |
| **Top left;Top right colwidth** | Widths of the two top tables relative to each other | `60%;40%` |
| **Update settings from string** | Open **Edit settings string**, which shows the whole configuration as one editable text. Paste a colleague's string to copy their layout; clear it to fall back to the defaults above | — |
| **Ok** | Write the report and open it | — |
| **Cancel** | Close without writing | — |

**Notes and messages.**

- With nothing selected: *"Must select at least 1 obsid in selected layer"*.
- A progress dialog says *"Generating report…"* with a **Cancel** button while the boreholes are written.

  > **Changed in 1.9.0:** the progress dialog with a working **Cancel** is new.
- A column-width field that is not two values separated by `;` is reported as *"Column width not entered correctly, must be like x;y. Was %s"* and `2*;3*` is used instead.
- All selected boreholes go into one report file, in obsid order.

**Data written.** None to the database — the tool reads `obs_points` and `stratigraphy` (see [[Database-tables]]) and writes one HTML file to a temporary folder.

---

### Water quality table
*Menu:* Midvatten ▸ Reports ▸ Water quality table · *Toolbar:* yes · *Requires:* a database selected in Settings, and a feature selection in the active layer

**What it does.** Writes one HTML table per selected observation point: a column per sampling date and a row per parameter, so a point's analyses can be read across time at a glance. Which table and which columns to use are settings, on the **WQual report** tab of the [[Settings]] dock.

**Steps**

1. Open the [[Settings]] dock, go to the **WQual report** tab and check **Table:**, **Parameter name:** and **Analysis value:** — these three must be set or the report refuses to run.
2. Make `obs_points` (or the `obs_p_w_qual_lab` view) the active layer.
3. Select the points. In the tutorial data, `Pz0917`, `Pz0918` and `Pz1005`.
4. **Midvatten ▸ Reports ▸ Water quality table**, or the toolbar button.
5. The report opens in your web browser.

![Water quality table: one table per selected observation point, one column per sampling date](images/1.9.0/reports_wqual_table.png)

Each table starts with a header row of the obsid repeated across the columns, then a `date_time` row and — if you set a sorting column — a third header row naming it. Below those come the parameter rows, labelled `parameter, unit` when a unit column is configured.

**Options**

All of these live on the **WQual report** tab of the [[Settings]] dock.

| Control | Meaning | Default |
|---|---|---|
| **Table:** | The table with water quality data | `w_qual_lab` |
| **Parameter name:** | Column holding the parameter name | `parameter` |
| **Analysis value:** | Column holding the value | `reading_txt` |
| **Unique date_time format** | How much of `date_time` counts as one column. `YYYY-MM-DD` merges every analysis from the same day into one column; a longer format keeps them apart | `YYYY-MM-DD` |
| **Unit column (empty if none):** | Column holding the unit. When set, the row label becomes `parameter, unit` and the unit is part of the row's identity, so the same parameter reported in two units gets two rows | `unit` |
| **Column for additional sorting:** | An extra column — sample depth, lab report number or similar — that becomes a third header row and separates columns that would otherwise merge | empty |

**Notes and messages.**

- If **Table:**, **Parameter name:** or **Analysis value:** is unset, nothing is written and the message bar says *"Water quality report is missing required settings: %s. Please configure them in Midvatten Settings."*
- Selection is checked before the tool starts. With nothing selected the message bar says *"Error, select at least one object in the qgis layer!"* and *"Error, you have to select some features!"*; if the active layer has no `obsid` field, *"Select a layer that has a 'obsid' field first."*; with no layer active at all, *"Error, you have to select a relevant layer!"*.
- Rows whose `date_time` is NULL are reported: *"Warning: Found rows with datetime = NULL. Column without date_time might be aggregated from multiple reports!"*
- A value that cannot be read is left blank, with *"Note!, the value for %s [%s] at %s, %s was not readable. Check your data!"* in the message bar.
- One column per sampling date means a point with a long history produces a very wide table. For many points, or a long history, [Compact water quality reports](#compact-water-quality-reports) is the better fit — it splits the data into a series of narrower tables.

**Data written.** None to the database — the tool reads the configured water quality table (`w_qual_lab` by default, see [[Database-tables]]) and writes one HTML file to a temporary folder.

---

### Compact water quality reports
*Menu:* Midvatten ▸ Reports ▸ Compact water quality reports · *Toolbar:* no · *Requires:* a database selected in Settings

**What it does.** The same data, arranged to fit on a page. It aggregates readings into a chosen `date_time` resolution, lays parameters out as rows and observations as columns (or the other way round), and then splits the result into a series of tables of a fixed number of data columns each, so the report can be printed or pasted into a document without running off the edge.

It also handles the awkward cases the plain [Water quality table](#water-quality-table) does not: several analyses in the same slot are combined by a method you choose rather than one silently winning, and a `depth` value is folded into the column header as `obsid (2 m)` so samples from different depths at the same point stay apart.

The window is titled **Compact water quality report**. Its settings are stored with the QGIS project.

**Steps**

1. Select the observation points you want in `obs_points`, or select the rows you want directly in a `w_qual_lab` layer.
2. **Midvatten ▸ Reports ▸ Compact water quality reports**.

![Compact water quality report settings](images/1.9.0/reports_compact_wqual_dialog.png)

3. Under **Table data**, choose whether to read from a database table (restricted to the selected obsids) or from the selected features of the active layer, and pick the **Value column**.
4. Set the **Aggregation**, **Table layout**, **Date_time layout** and sorting to taste.
5. Click **Ok**. The report opens in your web browser.

![Compact water quality report output for Pz0917](images/1.9.0/reports_compact_wqual_output.png)

That figure shows the beginning of a report for `Pz0917` alone: three header rows (`obsid`, `date_time`, `report`), ten data columns per table, and the parameters down the left-hand side. The next block of ten columns follows as the next table.

**Options**

| Control | Meaning | Default |
|---|---|---|
| **Table data** ▸ **Data from selected obsids in sql table** + *(table combo)* | Read from a database table, restricted to the obsids selected in the active layer. The table must contain `obsid`, `date_time`, `parameter`, `unit` and the value column | selected, `w_qual_lab` |
| **Table data** ▸ **Data from selected features in active layer** | Read from the selected features of the active layer instead — the way to report on a filtered or joined layer. With nothing selected, every feature is used. Check the reported row count: features from SQL-query layers can be invalid, and those are skipped | — |
| **Table data** ▸ **Value column** | The column holding the analysis value | `reading_txt` |
| **Aggregation** ▸ **Unique date_time format** | How much of `date_time` makes one slot: `YYYY-MM`, `YYYY-MM-DD`, `YYYY-MM-DD hh`, `YYYY-MM-DD hh:mm` or `YYYY-MM-DD hh:mm:ss` | `YYYY-MM` |
| **Aggregation** ▸ **Method** | How several readings falling in the same slot are combined: `concat` (list them all, comma separated), `avg`, `sum`, `min` or `max`. `avg` and `sum` fall back to `concat` when a value is not numeric | `concat` |
| **Table layout** ▸ **Number of data cols** | Data columns per table. The data is cut into successive tables of this width, and a parameter row with no value anywhere in a block is dropped from that table | `10` |
| **Table layout** ▸ **Rowheader colwidth %** | Percentage of the table width given to each row-header column; the data columns share what is left | `15` |
| **Table layout** ▸ **Empty row between tables** | Write the literal text `empty_row_between_tables` after each table, to be searched and replaced when pasting into a word processor | — |
| **Table layout** ▸ **Page brake between tables** | Insert a CSS page break after each table, so each one starts on a new printed page | — |
| **Date_time layout** ▸ **As columns** | Columns are obsid/date_time/report combinations; rows are parameters | selected |
| **Date_time layout** ▸ **As rows** | Columns are obsids; rows are parameter and date_time | — |
| **Header columns and sort order (only with Date_time layout as columns)** ▸ **sort1** / **sort2** / **sort3** | Which of `obsid`, `date_time` and `report` become header rows, and in which order the columns are sorted. Any of the three may be left empty | `obsid`, `date_time`, `report` |
| **Sort parameter rows** ▸ **alphabetically** | Sort the parameter rows by name | selected |
| **Sort parameter rows** ▸ **as source table** | Keep the order the rows came out of the source table or layer | — |
| **Update settings from string** | Open **Edit settings string**, which shows the whole configuration as one editable text — handy for sharing a layout or resetting it | — |
| **Ok** | Write the report and open it | — |

**Notes and messages.**

- With **As columns** and all three sort combos empty: *"Must give at least one column to sort by!"*, and nothing is written.
- A source that lacks one of the required columns gives *"The chosen table must contain columns %s"* (or *"The chosen layer must contain columns %s"*).
- Reading from the active layer reports *"Layer processed with %s selected features, %s read features and %s invalid features."* — check that the read count matches what you expected.
- **Data from selected features in active layer** with no layer active gives *"Must select a layer!"*.

**Data written.** None to the database — the tool reads the chosen table or layer (`w_qual_lab` by default, see [[Database-tables]]) and writes one HTML file to a temporary folder.
