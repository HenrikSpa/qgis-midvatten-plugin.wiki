Midvatten has three tools that change data already in the database, all under **Midvatten ▸ Edit data in database**. They all need a database selected in the [[Settings]] dock, and no Midvatten layer loaded in QGIS may be in edit mode.

| You want to | Use |
|---|---|
| Turn manual depth-to-water readings into water levels in metres above sea level | [Calculate w level from manual measurements](#calculate-w-level-from-manual-measurements) |
| Turn a logger's pressure readings into water levels, fix a drifting or wrongly placed logger series, delete bad periods, or organise readings into logger series | [Edit water level logger data](#edit-water-level-logger-data) |
| Turn readings of accumulated volume into average flow | [Calculate Aveflow from Accvol](#calculate-aveflow-from-accvol) |

Every example below uses the [[tutorial dataset|tutorial_data/README]]; the tables they write are described in [[Database-tables]].

---

### Calculate w level from manual measurements
*Menu:* Midvatten ▸ Edit data in database ▸ Calculate w level from manual measurements · *Toolbar:* yes · *Requires:* a database selected in Settings; `obs_points` must be the active layer in the Layers panel and not in edit mode; `obs_points` and `w_levels` not in edit mode

**What it does.** Fills in `w_levels.level_masl` for readings that only have a depth to water. For every row it copies `obs_points.h_toc` (top of casing) into `w_levels.h_toc` and then computes `level_masl = h_toc − meas`. The dialog states the formula: *"Water levels (in meter above sea level) will be calculated as:"* `obs_points.h_toc - w_levels.meas` *"(Top Of Casing - Measurement)"*.

The `h_toc` value is copied into each row on purpose: if the casing is later cut or raised and `obs_points.h_toc` changes, the levels already calculated still show which reference they were computed from.

**Steps**

1. Make `obs_points` the active layer in the Layers panel — clicking a row in another layer's attribute table is not enough. Without it the tool refuses to open: *"Error, you have to select/activate %s layer!"*
2. Select the observation points you want, for example `OW100`. (Skip this if you are going to press **All**.)
3. **Midvatten ▸ Edit data in database ▸ Calculate w level from manual measurements**, or the toolbar button. The **Calculate levels** window opens.

   ![Calculate water levels from manual measurements](images/2.0.0/edit_calc_w_level_dialog.png)
4. Set **From:** and **To:**. They start at `2099-01-01 00:00:00` and `2099-12-31 23:59:59`, so nothing is in range until you move **From:** back past your earliest reading — the calendar popup on each field makes that quick.
5. Decide whether to tick **Overwrite previous calculations** and **Stop if h_toc is null**.
6. Click **Selected** to calculate for the selected observation points, or **All** for every obsid that appears in `w_levels`.
7. The message bar says *"Calculation done, see log message panel"*; the log lists one line per obsid — *"H_toc added and level_masl calculated for"* `obsid;min date;max date;calculated number of measurements`. The window closes itself.

**Options**

| Control | Meaning | Default |
|---|---|---|
| **From:** … **To:** | Only `w_levels` rows whose `date_time` falls in this period are touched. Both fields have a calendar popup | `2099-01-01 00:00:00` to `2099-12-31 23:59:59` |
| **Overwrite previous calculations** | Checked: `h_toc` and `level_masl` are recalculated for every row in range. Unchecked: only rows where `level_masl` is NULL are touched | unchecked |
| **Stop if h_toc is null** | Checked: if `obs_points.h_toc` is NULL for any obsid in the run, nothing is calculated at all. Unchecked: those obsids are skipped and the rest are calculated | unchecked |
| **All** | Calculate for every obsid present in `w_levels`, ignoring the map selection | — |
| **Selected** | Calculate for the obsids selected in the active `obs_points` layer | — |
| **Cancel** | Close without calculating | — |

**Notes and messages.**

- Rows whose `meas` is NULL are never touched — there is nothing to subtract.
- With **Stop if h_toc is null** on and a NULL `h_toc` among the obsids, you get *"Adjustment aborted! There seems to be NULL values in your table obs_points, column h_toc."* and nothing is written. With it off, and every obsid missing `h_toc`, you get *"Adjustment aborted! All h_tocs were NULL."*
- **All** with an empty `w_levels` gives *"Adjustment aborted! No obsids in w_levels."*; **Selected** with nothing selected gives *"Adjustment aborted! No obsids selected."*
- The same calculation is available while importing field measurements — see the **Calculate level_masl from meas and h_toc** option of the FieldLogger importer in [[Import-data]].
- Levels coming from a logger are calculated with **Edit water level logger data** instead; this tool only touches `w_levels`.

**Data written.** `w_levels.h_toc` and `w_levels.level_masl` for the rows in range (see [[Database-tables]]).

---

### Edit water level logger data
*Menu:* Midvatten ▸ Edit data in database ▸ Edit water level logger data · *Toolbar:* no · *Requires:* a database selected in Settings, and `w_logger_series`, `w_levels_logger`, `w_levels` not in edit mode if they are loaded

**What it does.** This is the logger editor: the window where a raw logger series becomes usable water levels. It converts water head above the logger into `level_masl`, fits a series to your manual measurements, corrects drift, deletes bad periods, resolves duplicate timestamps and manages the `w_logger_series` metadata — all in an in-memory buffer with full undo, so nothing reaches the database until you press **Save**.

The window is titled **Edit water level logger (w_levels_logger) data**, with a ` *` appended while there are unsaved changes. It is a persistent window: picking the menu entry again raises the one you already have open.

#### Quick guide: the everyday workflow

Four steps cover the routine case — a logger you have calibrated before that has just received new readings. Everything else on this page is for the remaining situations.

1. **Pick the obsid** in the **Obsid** combo box. The editor loads the series and prepares the period for you: **From** is set to one millisecond after the last reading that already has a `level_masl`, **To** to `2099-12-31 23:59:59`, and **Elevation** to the logger position implied by that last calculated reading. Only the new, uncalculated readings are inside the period; the already-calibrated part is untouched by what follows.
2. **Press Calculate** on the **Adjust level** tab. The new readings get `level_masl = Elevation + head_cm / 100`, continuing the series at the previous logger position.
3. **Adjust the new part** so it agrees with the manual measurements (the blue circles): press **Fit to measurements (auto)** to let the editor compute and apply the offset, or switch on **move nodes** in the toolbar and drag the new part of the line up or down by eye. Use **← Undo** if a step went wrong.
4. **Save** — either press **Save**, or pick the next obsid and answer **Save** to *"You have unsaved changes for this logger. Save before switching?"*. Both write the changes to `w_levels_logger`.

When the logger has never been calculated — the obsid is listed as *"(uncalibrated)"* and the info line says *"There is no earlier known position for the logger in %s"* — there is no previous position to continue from, so **Elevation** is empty and **From** is set just before the first reading instead (with **To** still at `2099-12-31 23:59:59`), so the whole series is in the period. Type the logger elevation in metres above sea level and continue from step 2.

#### The window

![The logger editor with the OW100 logger series loaded](images/2.0.0/edit_loggereditor_overview.png)

The layout is one row of controls at the top, a left panel and the plot:

- **Obsid** combo box — every observation point that has rows in `w_levels_logger`. Nothing is loaded until you pick one; the status bar says *"Select the observation point with logger data to be adjusted."* An obsid is listed as *"(uncalibrated)"* when its latest reading has a `head_cm` but no `level_masl`.
- **Save**, and below it **← Undo** / **Redo →**.
- **Select period** — **From** and **To**, each with three helper buttons (see below).
- The tab strip: **Adjust level**, **Delete data**, **Series** (only when the database has the `w_logger_series` table) and **History**.
- The plot, with the matplotlib navigation toolbar underneath. Blue circles are the manual measurements — `w_levels.level_masl` for the same obsid, so run **Calculate w level from manual measurements** first if that column is still empty — labelled `<obsid> measurements`. The coloured lines are the logger water levels (`<obsid> logger water level`), the grey lines the raw head (`<obsid> logger head`), and black circles mark the nodes currently selected for editing (**Selected nodes**).

#### Choosing what to edit

Every edit applies to the readings inside **From**–**To**, narrowed further to the lines you have selected in the legend. Selecting nothing in the legend means all lines.

| Control | Meaning | Default |
|---|---|---|
| **Obsid** | The observation point to load. Changing it while there are unsaved changes asks *"You have unsaved changes for this logger. Save before switching?"* with **Save** / **Discard** / **Cancel** | none selected |
| **From** / **To** | The period to edit. **From** is pre-filled one millisecond after the last already-calculated reading, so a new calibration continues where the previous one ended; when no reading has a `level_masl` yet, **From** is set one millisecond before the first reading so the whole series is in the period. **To** is always pre-filled with `2099-12-31 23:59:59`. Change either field by typing, or with the helper buttons | see left |
| **Select in plot** | Click a point in the plot to use its date. One button per field | — |
| **From current extent** / **To current extent** | Take the date from the left or right edge of the current plot view — pan and zoom, then click | — |
| **From selection** / **To selection** | Take the earliest (or latest) date of the lines selected in the legend | — |
| *(legend)* | Click a legend entry — or the line itself — to select it; every other line fades. `Ctrl`-click adds and removes lines from the selection, and clicking the only selected one clears it. Selected lines are the only ones edited, and the confirmation reminds you with *"(Only selected series will be affected.)"* when you delete | all lines |
| **select nodes** (toolbar) | Drag a rectangle in the plot to set **From** and **To** from the enclosed points | off |
| **show crosshair** (toolbar) | A dashed horizontal and vertical crosshair that follows the pointer across the main plot and the reference subplot, for reading values off both at once | off |

#### Adjust level

![Adjust level tab](images/2.0.0/edit_loggereditor_adjust_level.png)

Two ways to get to a water level, plus three ways to correct one. The tab's own info line says it: the water level is calculated from the logger water head (`head_cm`) and the logger elevation, or adjusted by adding an offset.

| Control | Meaning | Default |
|---|---|---|
| **Elevation** + **Calculate** | Set `level_masl = Elevation + head_cm / 100` for every reading in range that has a `head_cm`. **Elevation** is the height of the logger sensor in metres above sea level, and is pre-filled with the logger position implied by the last already-calculated reading | last known logger position |
| **Offset** + **Add** | Add a constant to `level_masl` for every reading in range that already has one. Use it to shift a series that is calculated but sits too high or too low | empty |
| **Fit to measurements (auto)** | Compute the offset for you: each logger value is matched to the manual measurements within ± the search radius, and the mean difference becomes the offset, which is then added. The computed value is written into **Offset** so you can see it | — |
| **Auto-fit search radius** | How far from a measurement a logger reading may be and still be matched. Write a number and a time resolution, for example `60 minutes` | `60 minutes` |
| **adjust trend** (toolbar) | Correct drift. Two magenta diamonds appear at the first and last selected reading; drag either one and the correction is interpolated linearly between them, so the start and end move by the amount you dragged and everything in between moves proportionally | off |
| **move nodes** (toolbar) | Drag the selected part of the logger line up or down with the mouse. On release the distance you moved it is written into **Offset** and applied | off |

The info label under the obsid row tells you what the previous calibration was: *"Last pos. for logger in %s was %s masl at %s"*, or *"There is no earlier known position for the logger in %s"*.

**Fit to measurements (auto)** warns *"There was no match found between measurements and logger values inside the chosen period.\n Try to increase the search radius or adjust the period!"* when nothing pairs up. A search radius written without a unit gives *"Must write time resolution also, ex. %s"*.

**Adjust trend** needs at least two readings with a `level_masl` in range — otherwise the status bar says *"Need at least 2 points with level_masl in the selected range."* — and it refuses when they all share one timestamp: *"Selected points have the same timestamp — cannot define a trend."* Each adjustment is logged as *"Trend adjusted for %s (%s to %s): Δ_start=%.4f, Δ_end=%.4f"*.

#### Delete data

The tab explains: *"In this tab you may remove erroneous data from the database table w_levels_logger."* Set **From**/**To** (and select lines in the legend if you only mean some of them) and pick one of the two buttons. Both ask for confirmation first, and both are undoable until you save.

| Control | Meaning |
|---|---|
| **Set level_masl to NULL** | Keep the readings, throw away the calculated levels: *"Do you want to set level_masl to NULL for the period %s to %s for obsid %s in table %s?"* Use it to start a calibration over — `head_cm` is untouched, so **Calculate** can rebuild the levels |
| **Delete logger data** | Remove the rows entirely: *"Do you want to delete the period %s to %s for obsid %s from table %s?"* |

#### Series

Only shown when the database has the `w_logger_series` table. A series is one logger deployment or one import batch; its metadata — `source`, `instrument` (the serial number), `description`, `comment` — lives on the series row instead of being repeated on every reading. The logger importers create one series per file; this tab is where you split, merge and relabel them afterwards.

![Series tab, with the whole OW100 series selected](images/2.0.0/edit_loggereditor_series_tab.png)

The label at the top of the tab describes the current selection, for example *"Selected %d points: %s"* with a count per series and *"unassigned"* for readings with no series, or *"No points selected"*.

| Control | Meaning |
|---|---|
| **Series metadata**: **Source:**, **Instrument:**, **Description:**, **Comment:** | The four `w_logger_series` fields. When your selection is exactly one whole series, they are filled with its current values |
| **Create new series** | Make a new series from the form fields and move every selected reading to it. **Source:** is required — without it: *"Source is required to create a series."* |
| *(series combo box)* + **Assign to existing** | Move the selected readings to one of the obsid's existing series, listed as `source (id=…)` |
| **Apply changes** | Write the form fields back to the selected series. Enabled only when your selection covers a whole series — otherwise the tab says *"To edit series metadata, select the entire series."* |

Series changes are ordinary buffer edits: they appear in **History**, they undo and redo, and they are written in the same database transaction as your level adjustments when you press **Save**. A series that no reading points at any more is deleted from `w_logger_series` on save.

#### Undo, redo and History

Every operation — a calculation, an offset, a trend adjustment, a deletion, a series change — pushes a snapshot onto an undo stack of up to 200 states.

| Control | Meaning |
|---|---|
| **← Undo** / **Redo →**, or `Ctrl+Z` / `Ctrl+Shift+Z` | Step back and forward through the stack |
| **History** tab | The whole stack as a list, timestamped and labelled (`Set logger position`, `Adjust level`, `Adjust trend`, `Set to null`, `Delete data`, `Set series: …`). Click any entry to jump straight to that state. The current entry is bold and the last saved one is marked `[saved]` |

#### Saving

**Save** is enabled only while there are unsaved changes. It compares the buffer with what was loaded and writes just the difference: deleted rows are deleted, changed levels are updated, and a run of readings that all changed by the same rule is written as one range statement rather than one statement per row. Everything goes into a single transaction, so a failure leaves the database exactly as it was — *"Save failed while writing; the transaction was rolled back."*

Closing the window with unsaved changes asks *"You have unsaved changes. Save before closing?"* with **Save**, **Discard** and **Cancel**, under the title **Unsaved changes**.

#### Duplicate timestamps

Two rows for the same obsid that resolve to the same instant — usually the same period imported twice, with the timestamps written at different precision — cannot be told apart by an update, so the editor handles them separately.

![Duplicate timestamp warning banner and the red duplicate markers in the plot](images/2.0.0/edit_loggereditor_duplicates.png)

When the loaded obsid has any, a banner appears above the tabs reading *"⚠ %s duplicate timestamp(s) for this obsid."* with a **Resolve duplicates…** button, and red bars along the bottom of the plot show which periods are affected. They shrink as you resolve them. Saving with duplicates still present writes everything else and warns *"%s duplicate timestamp(s) were skipped while saving. Resolve duplicates to save edits at those times."*

**Resolve duplicates…** opens the **Resolve duplicate timestamps** dialog. It is non-modal — the main window stays usable, and the dialog follows your **From**/**To** as you change them, so you resolve one period at a time.

![Resolve duplicate timestamps dialog](images/2.0.0/edit_loggereditor_resolve_duplicates.png)

The header reads *"Resolving within %s – %s — %s of %s duplicate instants in range"*, and the duplicates in range are sorted into three groups:

| Group | What it offers |
|---|---|
| **Redundant (identical values)** | The rows agree, so one of them is simply superfluous: *"Keeps the higher datetime-precision row, drops the rest."* One button removes them all |
| **Different sources** | The rows come from different sources. One **Keep '…'** button per source keeps that source at the overlapping instants and drops the others |
| **Conflicts (values differ)** | Same timestamp, same source, different value — no automatic answer exists. *"These rows share a timestamp and source but differ in value. Use 'Show on plot' to compare them, then keep the correct line with 'Separate by datetime precision', select it and delete the other."* |

**Whole dataset** widens **From**/**To** to the whole loaded series, and each group has a **Show on plot** button that turns on **Separate by datetime precision**, selects the competing lines and zooms the plot to them. When a period is clean the dialog says *"No duplicate timestamps remain."* Every removal is an ordinary buffer edit — undoable, and written only on **Save**.

#### Reference series and plot options

The dock on the right, toggled from the plot toolbar, holds two things: reference series to plot beneath the logger data, and the plot options.

![Reference series dock with manual measurements plotted below the logger data](images/2.0.0/edit_loggereditor_reference_series.png)

A reference series is any table in the database drawn in a subplot under the main plot, sharing its x-axis — rainfall from `meteo`, a neighbouring well's `w_levels`, pumped volumes from `w_flow`. Use **+ Add**, **Edit** (or double-click a row) and **Remove** to manage them; the list shows each as `table · column · filters · style`. They are stored with the QGIS project, so they come back next time.

The **Reference series configuration** dialog:

| Control | Meaning | Default |
|---|---|---|
| **Table:** | The table to read. Every data table is listed except the `zz_*` data domains and the non-plottable helper tables | first table |
| **Y-column:** | The column to plot against `date_time`. The first numeric column is pre-selected | first numeric column |
| **Filters:** + **+ Add filter** | One row per filter: a **column** and a multi-select list of its distinct values, with a **Filter...** search box and a **✕** button to remove the row. One line is drawn per combination of the chosen values, so filtering `obsid` on two wells and `parameter` on two parameters gives four lines | none |
| **Resample:** + aggregation | Resample to a fixed interval — write it pandas-style, `1D` or `1h` — and aggregate with `sum`, `mean`, `max` or `min` | empty, `sum` |
| **Interpolate after resample** | Fill the gaps the resampling leaves | unchecked |
| **Normalize:** | **None**, **To date** (plus a date field: values relative to their value at that date), **Zero mean** or **Z-score**. Use it to compare series with different units or magnitudes | **None** |
| **Scale:** | Multiply the values by this factor | `1.0` |
| **Style:** | `line`, `marker`, `line+marker`, `step-pre` or `step-post` | `line` |
| **Label:** | The legend text. Left empty it is built from table, column and filters; with several filter combinations the combination is appended | empty (*auto*) |

The **Plot options** below the list change how the logger data itself is drawn. Any change takes effect on **Update plot**.

| Control | Meaning | Default |
|---|---|---|
| **Circle nodes for logger line** | *"Show circle markers at each data point on the logger line"* | checked |
| **Plot logger water head** | *"Plot the raw head_cm column as a separate line"* | checked |
| **Normalize head to logger line** | *"Shift head_cm line so its mean matches level_masl mean (visual only, no DB change)"* | checked |
| **Separate by source** | Draw one line per `source`, so two deployments or two imports are visibly different series — and can be selected and edited separately. Disabled when the database has no source information | checked |
| **Separate by import time** | One line per `created_at` value. With more than ten distinct values you are asked first, under the title **Many import timestamps**: *"Found {} distinct import timestamps. This may clutter the plot."* with **Group by hour**, **Group by day** and **Continue without grouping** | unchecked |
| **Separate by datetime precision** | One line per length of the stored `date_time` string. This is what makes two rows at the same instant visible as two lines, which is how duplicate conflicts are compared | unchecked |
| **Update plot** | Redraw with the current options | — |

> **Changed in 2.0.0:** the duplicate-timestamp workflow is new — the banner, the red period markers and the non-modal **Resolve duplicate timestamps** dialog — and a duplicate timestamp no longer makes **Save** fail. The **Series** tab is new, and series changes take part in undo/redo and are saved atomically with level adjustments. Undo/redo and the **History** tab, the reference series dock with its filters and plot options, the multicursor crosshair and the clearer adjust-trend markers are also new, and loading and saving are much faster on large and PostgreSQL datasets. The window now starts clean: no obsid is loaded until you choose one.

**Data written.** `w_levels_logger.level_masl` and `.series_id`, deleted `w_levels_logger` rows, and `w_logger_series.obsid`, `.source`, `.instrument`, `.description`, `.comment` — inserted, updated, and deleted when a series is left with no readings (see [[Database-tables]]). `w_levels` is only read, for the manual measurements drawn in the plot.

---

### Calculate Aveflow from Accvol
*Menu:* Midvatten ▸ Edit data in database ▸ Calculate Aveflow from Accvol · *Toolbar:* no · *Requires:* a database selected in Settings, a feature selection in the active layer, and `obs_points`, `w_flow` not in edit mode

**What it does.** Turns readings of accumulated volume into average flow. For each obsid and instrument it takes consecutive `Accvol` readings, divides the increase in volume by the elapsed time and writes the result as new `w_flow` rows with `flowtype` `Aveflow` and unit `l/s`. The dialog says it in full: *"Average flow (l/s) is about to be calculated and stored in table w_flow (parameter='Aveflow'). For the calculation, all values of accumulated volume ('Accvol') are assumed to be given in m3. Any existing values of 'Aveflow' will be left unchanged and only such values that are not already present in the database will be added."*

**Steps**

1. Select the observation points you want in the active layer — for example `PW1001`, which has `Accvol` readings from instrument `Flm1` in the tutorial data. Without a selection the tool refuses to open: *"Error, you have to select some features!"*
2. **Midvatten ▸ Edit data in database ▸ Calculate Aveflow from Accvol**. The **Calculate average flow** window opens.

   ![Calculate average flow from accumulated volume](images/2.0.0/edit_calc_aveflow_dialog.png)
3. Set **From:** and **To:** to span the `Accvol` readings you want to use. As in the level calculation, they start in 2099, so move **From:** back first.
4. Click **Selected** for the selected observation points, or **All** for every obsid that has `Accvol` readings.
5. The new rows are inserted and the window closes.

**Options**

| Control | Meaning | Default |
|---|---|---|
| **From:** … **To:** | Only `Accvol` readings inside this period are used. Both fields have a calendar popup | `2099-01-01 00:00:00` to `2099-12-31 23:59:59` |
| **All** | Use every obsid that has `Accvol` rows in `w_flow`, ignoring the selection | — |
| **Selected** | Use the obsids selected in the active layer | — |
| **Cancel** | Close without calculating | — |

**Notes and messages.**

- **Instruments are never mixed.** The readings are grouped by `obsid` and `instrumentid`, so two flow meters at the same point give two independent flow series. The question of all-or-selected is only about obsids, as the dialog says: *"(The question is only about obsid. Aveflow will always be calculated for ALL instrumentids for the selected obsid.)"*
- Each `Aveflow` row is dated at the end of the interval it describes, and carries the `comment` of the `Accvol` reading it was computed from. The very first reading of each series produces nothing — there is no earlier reading to subtract.
- A decreasing accumulated volume — a meter that was reset or replaced — gives a negative flow, and you are told: *"Please notice that negative flow was encountered."* Check those rows before trusting them.
- **All** with no `Accvol` anywhere gives *"No observations with Accvol found, nothing calculated!"*
- Rows that would duplicate an existing `w_flow` reading are not written, so running the tool twice over the same period is harmless.
- `Accvol` and `Aveflow` must exist in `zz_flowtype`; they are there by default in a new Midvatten database. Plot the result with the time series plot, see [[Plots]].

**Data written.** New `w_flow` rows — `obsid`, `instrumentid`, `flowtype` = `Aveflow`, `date_time`, `reading`, `unit` = `l/s`, `comment` (see [[Database-tables]]).
