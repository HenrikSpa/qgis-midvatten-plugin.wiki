# 4. Edit data

---

## Edit / update an existing observation point or line

1. Select the **obs_points** or **obs_lines** layer and start editing (click the pencil icon).
2. To change geometry: select the point or line and use the standard QGIS editing tools.
3. To change attribute data, either:
   - Open the attribute table and edit the relevant cells directly, or
   - Use the **Identify features** tool (the arrow + "i" icon) and click the feature to open its edit form.
4. Save and stop editing.

---

## Calculate w level from manual measurements

**Midvatten → Edit data → Calculate w level from manual measurements**

Derives water level in meters above sea level (`level_masl`) from manual depth-to-water measurements and the top-of-casing elevation (`h_toc`) stored in `obs_points`.

### Steps

1. Verify that `h_toc` (top of casing elevation, m a.s.l.) is correct in the **obs_points** attribute for the wells you want to calculate.
2. Select the obs_points features to calculate.
3. **Midvatten → Edit data → Calculate w level from manual measurements**
4. Set the date range for which to calculate.

> **Figure needed** — `images/calculate_w_lvl_masl_v2.png`
> _Show the "Calculate w level from manual measurements" dialog with the date range fields and the obsid list._

![Calculate w level](images/calculate_w_lvl_masl.png)

**Note**: Only calculate levels for the period you are confident about the measuring point — older data may have an uncertain `h_toc`.

---

## Edit water level logger data (LoggerEditor)

**Midvatten → Edit data → Edit water level logger data**

The LoggerEditor is an interactive tool for calibrating and editing time series from water level loggers. It plots logger data alongside manual measurements so you can visually verify and adjust the calibration.

> **Figure needed** — `images/loggereditor_main_v2.png`
> _Show the LoggerEditor with multiple subplots: the main logger series plot (top), the reference subplot panel (bottom), and the multicursor crosshair active across both subplots. The toolbar with the crosshair button highlighted should be visible._

### Opening the LoggerEditor

1. Select one or more observation points in the **obs_points** layer.
2. **Midvatten → Edit data → Edit water level logger data**

### Main plot

The upper area shows the logger time series (green line) and manual water level measurements (blue points). The x-axis is shared across all subplots.

### Reference subplot panel

A reference subplot panel below the main plot shows one or more reference series (e.g. logger data from a nearby well). Use this to compare trends across observation points.

- The **Reference series filter** lets you filter which reference series are displayed. With multiple filter values selected, one series is shown per cartesian-product combination of the selected filter values.

### Multicursor crosshair

Toggle the crosshair button in the toolbar to enable a synchronized crosshair across all visible subplots. Hovering over any subplot moves the crosshair in all subplots simultaneously, making it easy to compare values at the same timestamp.

### Calibration workflow

The goal is to adjust the logger's level readings so they match the manual measurements.

#### Set logger position

Enter the logger position (m above sea level) for a date range and click **Calibrate**:

1. Set **From** and **To** dates for the calibration period.
2. Enter the **logger position** (m a.s.l.) in the field.
3. Click **Calibrate**.

> **Figure needed** — `images/loggereditor_before_calibration_v2.png`
> _Show the LoggerEditor before calibration: the green logger line is offset from the blue manual measurement points. The "Logger position" field is empty._

> **Figure needed** — `images/loggereditor_after_calibration_v2.png`
> _Show the LoggerEditor after calibration: the green logger line aligns with the blue manual measurement points._

#### Set offset

Click **Change to offset** to calibrate using an additive offset to the current values instead of an absolute position.

#### Set From / To from the plot

1. Check **Circle nodes for logger line** and click **Update plot** to make nodes visible.
2. Select **Select from** or **Select to**, then click on the green logger line to set the date boundary from the plot.

#### Calibrate by best fit

Automatically calculates the best-fit offset to match logger values to manual measurements:

1. Set the period (From and To).
2. Click **auto set** (to set logger_pos from head) or **auto adjust** (to adjust existing level_masl values).
3. If measurements are excluded due to timestamp mismatch, increase the **Tolerance** value (e.g. `10 minutes`, `1 hours`, `1 days`).

#### Calculate offset from plot selection

Move the logger line interactively using the mouse:

1. Set the period (From and To).
2. Check **Circle nodes for logger line** and click **Update plot**.
3. Click **current** and then click a node on the green line.
4. Click **new** and click the y-position you want the node to move to.
5. Click **add** — the entire period is calibrated by the calculated difference.

### Undo / Redo

The LoggerEditor supports up to **200 undo/redo states**. Use the standard keyboard shortcuts:
- **Ctrl+Z** — undo
- **Ctrl+Y** / **Ctrl+Shift+Z** — redo

Or use the **backward / forward** navigation buttons in the toolbar.

### Toolbar summary

| Button | Action |
|---|---|
| Crosshair | Toggle multicursor crosshair across all subplots |
| Backward / Forward | Navigate undo/redo history |
| Circle nodes | Show/hide circular markers on the logger line nodes |
| Plot original logger head | Show/hide the raw head values (before calibration) |
| Normalize head to logger line | Rescale head line to start at the same value as logger line |

---

## Calculate Aveflow from Accvol

**Midvatten → Edit data → Calculate Aveflow from Accvol**

Calculates the average water flow (l/s) from accumulated volume readings (m³) stored in the `w_flow` table.

### Steps

1. Select observation points in the **obs_points** layer.
2. **Midvatten → Edit data → Calculate Aveflow from Accvol**
3. In the dialog, set the time span and choose **All** or **Selected** observation points.

> **Figure needed** — `images/average_flow_v2.png`
> _Show the Calculate Aveflow dialog with the time span selector and All/Selected radio buttons._

![Calculate Aveflow](images/average_flow.png)
