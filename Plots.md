Midvatten has six plotting tools, all under **Midvatten ▸ Plots** and all on the toolbar. They read the database and draw with matplotlib; none of them writes anything back.

| You want to | Use |
|---|---|
| Plot one column of one table against time for the selected observation points | [Time series plot](#time-series-plot) |
| Plot up to three y-columns against an x-column, for example seismic ground and bedrock along a line | [Scatter plot](#scatter-plot) |
| Look at borehole logs side by side, coloured by geology or by capacity | [Stratigraphy plot](#stratigraphy-plot) |
| Draw a geological cross section along a line, with water levels, terrain, well screens, TEM resistivity and profile images | [Section plot](#section-plot) |
| Build your own chart from any table and column, with filters, styles and templates | [Custom plots](#custom-plots) |
| Classify water types from major ion chemistry | [Piper diagram](#piper-diagram) |

Every example below uses the [[tutorial dataset|tutorial_data/README]]. The colours and patterns the stratigraphy and section plots draw come from the data domain tables `zz_stratigraphy_plots`, `zz_capacity_plots` and `zz_screen_plots` — see [[Data-domains]].

Reports (drill reports and water quality tables) live on their own page: [[Reports]].

---

### Time series plot
*Menu:* Midvatten ▸ Plots ▸ Time series plot · *Toolbar:* yes · *Requires:* a database selected in Settings, and a feature selection in the active layer

**What it does.** Plots one column of one table against `date_time`, one line per selected observation point. Which table and which column is a setting, not a question the tool asks — you choose them once on the **TSplot** tab of the [[Settings]] dock and every plot after that uses them. The plot window title is the table name and the y-axis label is the column name.

The tool reads the `obsid` column of the *active layer* and then queries the chosen table for those obsids, so any layer with an `obsid` column works: `obs_points`, one of the `obs_p_w_*` views, or a filtered layer of your own.

**Steps**

1. Open the [[Settings]] dock, go to the **TSplot** tab and pick **Table:** and **Column:** — for example `w_levels` and `level_masl`, or `w_levels_logger` and `level_masl`, or `w_qual_field` and `reading_num`.
2. Make the layer holding the observation points active in the Layers panel.
3. Select the points you want. With the tutorial data, select `Pz0903`, `Pz0915` and `Pz0916` — three piezometers whose levels sit in the same range, so all three curves stay readable.
4. **Midvatten ▸ Plots ▸ Time series plot**, or the toolbar button.

![Time series plot of w_levels.level_masl for three selected wells](images/2.0.0/plots_tsplot.png)

The window is an ordinary matplotlib figure: the navigation toolbar zooms, pans and saves to file, and the legend can be dragged out of the way.

**Options**

All of these live on the **TSplot** tab of the [[Settings]] dock.

| Control | Meaning | Default |
|---|---|---|
| **Table:** | The table to read. The label beside it shows the table status | `w_levels` |
| **Column:** | The column plotted on the y-axis. The list is filled from the chosen table | `level_masl` |
| **Dot markers on line** | Draw a circle marker at every reading in addition to the line | unchecked |
| **Step-plot** | Draw the series as steps (`steps-pre`) instead of straight lines between readings. Use it for values that hold until the next reading, such as pumping rates | unchecked |

**Notes and messages.**

- Selection is checked before the tool starts. With nothing selected the message bar says *"Error, select at least one object in the qgis layer!"* and *"Error, you have to select some features!"*; if the active layer has no `obsid` field, *"Select a layer that has a 'obsid' field first."*; with no layer active at all, *"Error, you have to select a relevant layer!"*.
- Past that check the tool has messages of its own — *"Please select at least one point with time series data"* and *"Please select a layer with time series observation points"* — which you can still hit when the active layer changes between the check and the plot.
- Readings are ordered by `date_time` and joined with a straight line, so a long gap in a series shows up as one long segment. If you want gaps broken open, use [Custom plots](#custom-plots), which has a **Discontinuous plot if time step > days** setting.
- The tool plots exactly one column. To compare two different columns or two different tables in one chart, use [Custom plots](#custom-plots).

**Data written.** None — this tool only reads.

---

### Scatter plot
*Menu:* Midvatten ▸ Plots ▸ Scatter plot · *Toolbar:* yes · *Requires:* a database selected in Settings, and a feature selection in the active layer

**What it does.** Plots up to three y-columns against one x-column, one set of lines per selected feature. It is meant for data measured along a line rather than over time: `seismic_data` and `vlf_data` are linked to `obs_lines`, so the natural x-column is `length` (distance along the line) and the y-columns are `ground`, `bedrock` and `gw_table`.

Like the time series plot it reads the `obsid` column of the active layer and takes table and columns from the [[Settings]] dock, this time from the **XYplot** tab. Each series is labelled with the obsid and the column name, so three selected lines with two y-columns give six legend entries.

**Steps**

1. In the [[Settings]] dock, **XYplot** tab: set **Table:** to `seismic_data`, **x-column:** to `length`, **y1-column:** to `ground` and **y2-column:** to `bedrock`. Leave **y3-column:** empty unless you want a third series.
2. Make `obs_lines` the active layer.
3. Select the lines to plot — in the tutorial data the seismic lines `S1`, `S2` and `S3`.
4. **Midvatten ▸ Plots ▸ Scatter plot**, or the toolbar button.

![Scatter plot of seismic_data for three selected obs_lines](images/2.0.0/plots_xyplot.png)

**Options**

All of these live on the **XYplot** tab of the [[Settings]] dock.

| Control | Meaning | Default |
|---|---|---|
| **Table:** | The table to read | `seismic_data` |
| **x-column:** | The column plotted on the x-axis, and the column the rows are sorted by | `length` |
| **y1-column:** | First y-series. Always plotted | `ground` |
| **y2-column:** | Second y-series. Leave empty to plot only y1 | `bedrock` |
| **y3-column:** | Third y-series. Leave empty to plot only y1 and y2 | empty |
| **Dot markers on lines** | Draw a circle marker at every point in addition to the line | unchecked |

**Notes and messages.**

- Selection is checked before the tool starts. With nothing selected the message bar says *"Error, select at least one object in the qgis layer!"* and *"Error, you have to select some features!"*; if the active layer has no `obsid` field, *"Select a layer that has a 'obsid' field first."*; with no layer active at all, *"Error, you have to select a relevant layer!"*.
- The tool's own fallbacks are *"Please select at least one point with xy data"* and *"Please select a layer containing observations with xy data"*.
- The y-axis label is the three column names stacked on separate lines, so it reads correctly even when only one or two are used.
- Rows where a y-column is NULL break the numeric conversion, so keep the chosen columns filled for the features you plot.

**Data written.** None — this tool only reads.

---

### Stratigraphy plot
*Menu:* Midvatten ▸ Plots ▸ Stratigraphy plot · *Toolbar:* yes · *Requires:* a database selected in Settings, and a feature selection in the active layer

**What it does.** Draws the selected boreholes as vertical bars side by side, one bar per observation point, each layer coloured and hatched according to its `stratigraphy.geoshort` (or its `stratigraphy.capacity`), with the layer text written beside the bar. The bars are drawn to a shared elevation scale, so layers at the same level line up across boreholes.

The top of each bar is read from the *active layer's* `h_gs` field, and the layers themselves from the `stratigraphy` table. That means the active layer has to carry the attributes: `obsid`, `h_gs` (or `h_toc`) and, for boreholes with no stratigraphy rows at all, `length`. `obs_points` and the `obs_p_w_strat` view both do.

The bars are ordered along whichever coordinate axis spreads the selected points furthest — east–west if that distance is the larger, otherwise south–north — so a roughly linear set of boreholes comes out in the order you would walk them. For a real cross section along a chosen line, with terrain and water levels, use the [Section plot](#section-plot) instead.

**Steps**

1. Make `obs_points` (or the `obs_p_w_strat` view, which only holds points that have stratigraphy) the active layer.
2. Select the boreholes. In the tutorial data, `Pz0903`, `Pz0905`, `Pz0917` and `Pz0918` all have several layers each.
3. **Midvatten ▸ Plots ▸ Stratigraphy plot**, or the toolbar button. The **Identify Results** window opens.

![Stratigraphy plot for four selected piezometers](images/2.0.0/plots_stratigraphy.png)

4. Switch between **Geo** and **Hydro** colouring, and choose what text to write beside each layer.
5. **Print** opens the system print dialog (landscape by default), which is also how you get the diagram to PDF.

**Options**

| Control | Meaning | Default |
|---|---|---|
| **Geo** | Colour and hatch each layer from its `geoshort`, using `zz_stratigraphy_plots.color_qt` and `zz_stratigraphy_plots.brush_qt` | selected |
| **Hydro** | Colour each layer from its `capacity` instead, using `zz_capacity_plots.color_qt` | — |
| **Show text** | Write text beside each layer. Uncheck for bare bars | checked |
| *(text combo)* | What to write: `geology`, `comment`, `geoshort`, `hydro`, `hydro explanation` or `development`. `hydro explanation` writes the `explanation` from `zz_capacity` rather than the code itself | `geology` |
| **Print** | Open the print dialog and print the diagram as drawn | — |
| **Close** | Close the window | — |

**Notes and messages.**

- A `geoshort` with no matching row in `zz_stratigraphy_plots` is drawn white and unhatched; a `capacity` with no match in `zz_capacity_plots` is drawn white. Adding your own codes is a matter of adding rows to those tables — see [[Data-domains]].
- If the data domain tables cannot be read at all the plugin falls back to a built-in dictionary and says *"Reading zz_strat* tables failed. Using default dictionary instead"* (or, for the capacity colours, *"Getting hydrocolors from database failed, using fallback method!"*).
- Selection is checked before the tool starts. With nothing selected the message bar says *"Error, select at least one object in the qgis layer!"* and *"Error, you have to select some features!"*; if the active layer has no `obsid` field, *"Select a layer that has a 'obsid' field first."*; with no layer active at all, *"Error, you have to select a relevant layer!"*.
- Past the check, an empty selection gives *"No selection: No features are selected"*. A borehole whose stratigraphy rows are inconsistent gives *"Data sanity problem, obsid: %s\n%s"* and the plot is not drawn; any other failure gives *"The stratigraphy plot failed, check Midvatten plugin settings and your data!"* with the details in the log panel.
- An empty window showing *"No data to display"* means none of the selected points had usable stratigraphy rows.
- Points whose `h_gs` is empty are placed using `h_toc`, or at −1 if that is missing too, and the message bar says *"%s obsids: h_gs missing, used h_toc or -1 instead."* with the obsids listed in the log.
- A borehole with no rows in `stratigraphy` is still drawn, as a single blank layer down to its `length`.
- The window is resizable, and widening it is usually what you want — the bars share the width evenly, so four boreholes in a 500-pixel window are narrow.

**Data written.** None — this tool only reads.

---

### Section plot
*Menu:* Midvatten ▸ Plots ▸ Section plot · *Toolbar:* yes · *Requires:* a database selected in Settings

**What it does.** Projects everything you have onto one profile line: stratigraphy bars for the boreholes near the line, water levels for chosen dates, ground and bedrock surfaces sampled from DEM rasters, well screens, seismic data from `seismic_data`, a TEM resistivity inversion from `tem_data`, and background images from `profile_images`. It opens as a dock — **Midvatten Section Plot** — with a **Plot** tab and a **Settings** tab, so you can change a setting and press **Replot** without losing the plot.

The x-axis is the distance along the section line and is labelled with the line's own name, for example *Distance along section vlf02*.

#### Before you start

The tool works from the *current* layer and its selection:

1. Make `obs_lines` (or any line layer) the active layer and select **exactly one** line feature — that line defines the section.
2. Select the observation points you want in `obs_points`. With the tutorial data, select the line `vlf02` and the six points within about 400 m of it (`Pz1042`–`Pz1046` and `Pz1203`).
3. **Midvatten ▸ Plots ▸ Section plot**, or the toolbar button.

You can also run it with no line at all: select points in a point layer only, and the bars are lined up south–north or west–east instead. The plugin says so — *"No line layer was selected. The stratigraphy bars will be lined up from south-north or west-east and no DEMS will be plotted."*

#### The Settings tab

![Section plot settings panel, on the dock's Settings tab](images/2.0.0/plots_section_dialog.png)

**Replot** at the top redraws with the current settings. Below it are six collapsible groups. Most settings are remembered with the QGIS project.

**Water levels**

| Control | Meaning | Default |
|---|---|---|
| **W level table:** | Table to take water levels from. Tables that cannot hold levels (`seismic_data`, `w_flow`, `stratigraphy` and similar) are not offered | `w_levels` |
| **Include views** | Also offer database views in the list above | unchecked |
| **Specific dates** | Plot the water level as it stood on given dates. One date per line in **Date time for water level:**; each line becomes its own water level line in the plot | checked |
| **Interactive mode** | Plot the whole series instead and give the figure a date slider. **Resample rule** is a pandas offset alias (`1D`, `1M`, …), **Resample offset** shifts the resampling window, **Resample how** is the aggregation (`mean`, `max`, …) and **Skip NaN** drops resampled steps with no data | unchecked |

**Digital elevation models**

| Control | Meaning | Default |
|---|---|---|
| *(raster list)* | Select the single-band float rasters to sample along the line. They must be loaded in the QGIS project **and have the same CRS as the section line layer** — rasters in another CRS are not listed (see the notes below). Select more than one to draw, for example, both a ground surface and a bedrock surface | none |
| **Sampling distance (m)** | Node spacing of the sampled DEM line. `1` gives a node every metre; `0` picks a resolution automatically | `0.0` |
| **Graded coloration** | Fill below each DEM line with a colour gradient. Colours come from a polygon layer named after the raster with `_secplotcolor` appended (for example `groundsurface` and `groundsurface_secplotcolor`), whose categorised symbology supplies the fill colours and the legend labels | checked |
| **Depth (m)** | How far below the raster the gradient reaches | `2.0` |
| **Number of layers** | Number of graded bands. More bands are smoother and slower | `20` |
| **Maximum opacity** / **Minimum opacity** | Opacity of the topmost and bottom band | `0.8` / `0.0` |

**Bars**

| Control | Meaning | Default |
|---|---|---|
| **Drillstop:** | An SQL `LIKE` pattern matched against `obs_points.drillstop`. Boreholes that match get the bedrock symbol at their bottom | `%bedrock%` |
| **Layer text:** | Text written beside each stratigraphy layer: `geology`, `geoshort`, `capacity`, `hydroexplanation`, `development` or `comment`. Empty writes nothing | empty |
| **Alignment:** **Center** / **Edge** | Whether that text is centred on the bar or set beside its edge | **Center** |
| **Layers:** **Geology** / **Hydrology** / **None** | Colour the bars from `geoshort` (`zz_stratigraphy_plots`), from `capacity` (`zz_capacity_plots`), or draw no stratigraphy at all | **Geology** |
| **Barwidths:** **% of profile** / **% of plot** + value | Bar width, either as a percentage of the section length or of the plot width. It also sets the DEM sampling interval | **% of plot**, `2.0` |
| **Obsid labels** | Write the obsid above each bar | checked |
| **Screens:** | Draw well screens from the `screen` table: **None**, **Behind** the stratigraphy bars, or **On top** of them | **Behind** |
| **Screen width factor:** | Screen width relative to the stratigraphy bar width, 0.1–2.0. Above 1 the screen sticks out past the bar, which is what makes it visible when drawn **Behind** | `1.2` |
| **Screen text:** | Text written beside each screen: `screenshort`, `screen`, `comment`, `diam_inner` or `diam_outer`. Empty writes nothing | empty |

**TEM inversion model**

| Control | Meaning | Default |
|---|---|---|
| **Inversion model name** | Which inversion from `tem_data` to paint. The list holds the `inversion_name` values belonging to the selected line; empty paints nothing | empty |
| **Plot data fit** | Add a second axes above the section showing `tem_data.data_fit` along the line | unchecked |
| **Colormap** | Any matplotlib colormap | `jet` |
| **Colormap normalization** | `log` or `linear` scaling of resistivity to colour | `log` |
| **Colormap vmin / vmax** | Fix the colour scale to a resistivity range. Left empty, the range is taken from the values above the depth of investigation | empty |
| **Shading** | `nearest` (one solid colour per cell) or `gouraud` (interpolated corners) | `nearest` |
| **Alpha above doi** / **Alpha below doi** | Opacity above and below the depth of investigation, 0–1. The lower default below the DOI is what makes the unreliable part of the model read as faded | `1.0` / `0.7` |
| **Edgecolors** | Colour of the cell edges (`none`, `face`, or a colour name) | empty (`none`) |
| **Snap** | Snap the mesh to pixel boundaries | unchecked |
| **Rasterized** | Rasterize the mesh when saving to a vector format. Faster and smaller for large models | unchecked |

**Images**

| Control | Meaning | Default |
|---|---|---|
| *(image list)* | The `profile_images.alias` values registered for the selected line. Select one or more to draw them behind or over the section, positioned by their `extent_left_right_top_bottom` | none |
| **zorder(s)** | Drawing order. One value, or a `;`-separated list matching the alphabetical order of the selected images | `1` |
| **alpha(s)** | Opacity, 0–1. One value or a `;`-separated list, same rule | `1.0` |
| **clip** | Clip each image with its `clip_left_right_top_bottom` before placing it | checked |

**Plot settings**

| Control | Meaning | Default |
|---|---|---|
| **Legend** | Draw the legend | checked |
| **Plotsize:** **Dynamic** / **Fixed** | **Dynamic** fits the figure to the dock; **Fixed** uses `figure.figsize` from the style file | **Dynamic** |
| **Templates:** list with **Load**, **Edit**, **Save as...**, **Import**, **Remove** | Named collections of plot settings and matplotlib `rcParams`. **Load** applies one, **Edit** opens the loaded one for editing without saving, **Save as...** writes it to a file, **Import** adds template files and **Remove** takes one off the list without deleting the file. The label beside the list shows which template is loaded, or `(manual)` when the settings have been changed by hand | `(manual)` |

#### Well screens

> **Changed in 2.0.0:** the screen overlay is new. It draws the rows of the `screen` table, with the style of each screen taken from `zz_screen_plots`.

Set **Screens:** to **Behind** or **On top** and the screened interval of every plotted borehole is drawn as its own bar. **Behind** with a **Screen width factor** above 1 leaves the screen visible as a collar around the stratigraphy bar; **On top** covers the stratigraphy instead. Each screen's fill colour, edge colour, hatch and line width come from the `zz_screen_plots` row matching its `screen.screenshort`, falling back to the `default` row — so `pvc solid`, `jws` and `stainless` can each look different, and they appear in the legend as `screen pvc solid`, `screen jws` and so on.

![Section along vlf02 with well screens drawn behind the stratigraphy bars](images/2.0.0/plots_section_screens.png)

If `zz_screen_plots` cannot be read the plugin still draws the screens, with a plain fallback style and the message *"Getting screen styles from zz_screen_plots failed, using fallback"*.

#### TEM inversion models

> **Changed in 2.0.0:** support for TEM2Go inversion models, including the data-fit subplot and gaps in the model, is new.

Rows in `tem_data` hold, per position along the line, an elevation, a depth of investigation and matching lists of layer thicknesses and resistivities. Pick the model under **Inversion model name** and it is painted as a resistivity section under the boreholes; everything below the DOI is drawn at the lower **Alpha below doi** so you can see at a glance where the model stops being reliable.

![Section along vlf02 with the TEM inversion tutorial_inversion painted](images/2.0.0/plots_section_tem.png)

If the database has no `tem_data` table the combo box is empty and its tooltip says *"Upgrade (export) the database to add the table tem_data."* The `profile_images` list behaves the same way, showing *"Table profile_images missing in database."* Both tables are added by exporting to a new SpatiaLite database — see [[Export-data]].

#### Working with the figure

The figure carries the usual matplotlib navigation toolbar plus two Midvatten buttons:

| Button | What it does |
|---|---|
| **Reverse x-axis** | Flip the section left to right, for when the line was digitised in the direction opposite to how you want to present it |
| **Detach fig** | Move the figure out of the dock into its own window, so it can be made large or put on a second screen |

> **Changed in 2.0.0:** **Reverse x-axis** and **Detach fig** are new, and so is the section line name in the x-axis label.

**Right-click anywhere in the section** and QGIS flashes the corresponding position on the section line in the map canvas — the quickest way to answer "where along the line is this?".

**Notes and messages.**

- The tool refuses to run without an active layer (*"You must select at least one layer and one feature!"*), with a non-vector active layer (*"You must activate the vector line layer that defines the section."*) and with more than one line selected (*"You must select only one line feature that defines the section"*).
- **No DEM in the raster list?** The list only offers single-band rasters whose CRS is identical to the section line layer's CRS; everything else is left out. The most common cause is a DEM in one CRS and the line layer in another (for example a DEM in EPSG:3006 and a line layer in EPSG:4326). When that happens the message bar says *"One or more layers were omitted due to unfulfilled requirements, see log message panel."* and the log panel names each layer: *Sectionplot: Layer "<name>" omitted due to wrong CRS ("<line CRS>" is required, was "<raster CRS>".* — or *omitted due to more than one layer band* for multi-band rasters. Reproject the DEM to the line layer's CRS (or use a line layer in the DEM's CRS), then open the section plot again.
- If `obs_points` is in edit mode the section is drawn without boreholes: *"Layer obs_points is in editing mode! Plotting without observations!"*
- The settings panel can be floated out of the dock; it then becomes a window titled **Sectionplot settings**.
- Profile line layers without an `obsid` column are supported — the line just contributes its geometry, and TEM data, profile images and seismic data (which are all keyed on `obs_lines.obsid`) are skipped.

**Data written.** None — this tool only reads. The tables it draws from are `stratigraphy`, `screen`, `w_levels` (or whichever **W level table:** you choose), `seismic_data`, `tem_data` and `profile_images` (see [[Database-tables]]), styled through `zz_stratigraphy_plots`, `zz_capacity_plots` and `zz_screen_plots` (see [[Data-domains]]).

---

### Custom plots
*Menu:* Midvatten ▸ Plots ▸ Custom plots · *Toolbar:* yes · *Requires:* a database selected in Settings

**What it does.** The general-purpose chart builder: pick any table, any x-column and y-column, filter the rows two ways, and plot up to three such series in one chart. It is the tool to reach for when the [Time series plot](#time-series-plot) is too rigid — different tables in one figure, a filtered subset, a rolling mean, a derived rate.

It is a persistent window (**Custom plot generator for Midvatten plugin**): choosing the menu entry again raises the one you already have open.

![Custom plot generator with a water level chart](images/2.0.0/plots_custom_dialog.png)

**Steps**

1. **Midvatten ▸ Plots ▸ Custom plots**, or the toolbar button.
2. On **Tab 1**, choose **Table:**, **x-axis:** and **y-axis:** — for example `w_levels`, `date_time` and `level_masl`.
3. Choose **Filter #1** (typically `obsid`) and select the values you want in the list below it. **From selection** picks the values matching the current map selection.
4. Choose a **Plot type**.
5. Click **Plot chart**. The chart appears on the **Plot** tab.
6. Repeat on **Tab 2** and **Tab 3** for further series, then **Plot chart** again — all three tabs are drawn into the same axes.

**Options**

Each of **Tab 1**, **Tab 2** and **Tab 3** has the same controls:

| Control | Meaning | Default |
|---|---|---|
| **Table:** / **x-axis:** / **y-axis:** | The source of this series | `w_levels`, `date_time`, `level_masl` on Tab 1; empty on Tab 2 and 3 |
| **Filter #1** / **Filter #2** | Two filter columns; select values in the list under each. Only rows matching both filters are plotted | empty |
| **Filtersettings** ▸ **Dependent filtering** | Only offer values in one filter list that survive the other filter's selection | unchecked |
| **Filtersettings** ▸ **From selection** | Fill the filter selection from the features selected in the active layer, matching on the filter column name | — |
| **Filtersettings** ▸ *(list filter)* | Type to narrow the value list; `;` separates several words, matching is case insensitive | empty |
| **Plot type** | `line`, `line and marker`, `line and cross`, `marker`, `step-pre`, `step-post` or `frequency`. `step-pre`/`step-post` suit values that hold until the next reading; `frequency` (time plots only) plots the rate of change per second between consecutive readings instead of the values themselves | `line` |
| **Show plot settings** ▸ **Remove mean** | Subtract the series mean, to compare shapes rather than levels | unchecked |
| **Show plot settings** ▸ **y scaling factor** / **y offset** | Apply `y = ax + b` to the series, for putting two differently scaled quantities on one axis | empty |

Below the tabs:

| Control | Meaning | Default |
|---|---|---|
| **Discontinuous plot if time step > days** | Break the line where consecutive readings are further apart than this many days, so gaps in a series read as gaps. `0` never breaks | `0.00` |
| **Plot chart** | Draw all three tabs into the chart | — |
| **Redraw** | Reload the selected style file and redraw the existing chart without re-querying the database. Use it after changing a style, or after editing the figure with matplotlib's own *Edit curves lines and axes parameters* dialog, which leaves the axes and labels needing a redraw. It does nothing until you have pressed **Plot chart** once | — |
| **Save as csv** | Write the data behind the current chart to a CSV file | — |

The **Settings** tab of the window holds the appearance settings:

| Control | Meaning | Default |
|---|---|---|
| **Chart settings** ▸ **Grid** | Draw the grid | checked |
| **Chart settings** ▸ **Legend** with **Legend x-pos** / **Legend y-pos** | Draw the legend and place it | checked |
| **Chart settings** ▸ **Axes limits** **xmin** / **xmax** / **ymin** / **ymax** | Fix the axis ranges. The x fields are date pickers, but they are used for xy plots as well | auto |
| **Chart settings** ▸ **Regular xaxis interval** | Tick marks at regular intervals only. Unchecked, ticks also land on the first day of a month, first hour of a day and so on | unchecked |
| **Styles** ▸ *(style list)* | The matplotlib style used for the plot, listed from your stylelib folder | Midvatten default |
| **Styles** ▸ **Plotsize:** **Dynamic** / **Fixed** | Fit the figure to the window, or use `figure.figsize` from the style file | **Dynamic** |
| **Styles** ▸ **Import** / **Open folder** / **Save As...** | Import a `.mplstyle` file into the stylelib, open the stylelib folder, or save the selected style to a file | — |
| **Styles** ▸ **Available settings** | Write the list of settable `rcParams` to the log panel | — |
| **Styles** ▸ **Fix styles...** | Open the [Fix style files](#fix-style-files) dialog | — |

#### Fix style files

> **Changed in 2.0.0:** this dialog is new. It repairs style files that were written against a different matplotlib version.

Matplotlib renames and removes `rcParams` keys between versions, and a style file containing a key this matplotlib does not know makes the plot fail. **Fix styles...** scans every `.mplstyle` file in your stylelib folder (under matplotlib's config directory) and lists what it found.

![Fix style files dialog](images/2.0.0/plots_custom_fix_styles.png)

Each row is one style file, either *"%s  —  OK"* or *"%s  —  %d unknown key(s): %s"* naming the offending keys. Files with unknown keys start out ticked.

| Control | Meaning |
|---|---|
| **Select all** / **Deselect all** | Tick or untick every file |
| **Fix selected** | Rewrite the ticked files with the unknown keys removed; comments, blank lines and every recognised key are kept as they were. Enabled only while something is ticked |
| **Close** | Close without changing anything |

After a fix the message bar reports *"Fixed %d style file(s): %s"* and the list is rescanned, so the fixed files show as OK.

**Notes and messages.**

- All three tabs must agree on the kind of x-axis. Mixing a `date_time` x-column on one tab with a numeric one on another gives *"Plotting both xy and time plot at the same time doesn't work! Check the x-y axix settings in all tabs!"*
- Clicking a point in the chart annotates it with its values.
- The tab layout, tables, columns, filters, titles and style are stored with the QGIS project, so a project reopens with the chart you last set up.

**Data written.** None to the database. **Save as csv** writes a file where you choose.

---

### Piper diagram
*Menu:* Midvatten ▸ Plots ▸ Piper diagram · *Toolbar:* yes · *Requires:* a database selected in Settings; a feature selection in the active layer; `w_qual_lab` and `w_qual_field` not in edit mode if they are loaded

**What it does.** Draws the classic Piper diagram — two ternary plots and a diamond — from the major cations and anions in `w_qual_lab`. One marker is plotted per sample (per `obsid` and `date_time`) in each of the three fields, so water types can be read off and compared between points.

Concentrations must be stored **in mg/l**; the plugin converts them to meq/l itself. A sample is plotted only when *all seven* parameters (Cl, HCO₃, SO₄, Na, K, Ca, Mg) are present for that obsid and date — a sample missing one of them is silently left out.

**Steps**

1. Open the [[Settings]] dock and go to the **Piper** tab.
2. Set the seven parameter fields to the parameter names your database actually uses. Each combo box is filled from the parameter values found in `w_qual_lab`.
3. Choose **Markers unique for:**.
4. Make `obs_points` (or a view over it) the active layer and select the points to plot.
5. **Midvatten ▸ Plots ▸ Piper diagram**, or the toolbar button.

![Piper diagram of the selected observation points](images/2.0.0/plots_piper.png)

**Options**

All of these live on the **Piper** tab of the [[Settings]] dock.

| Control | Meaning | Default |
|---|---|---|
| **Cl, Chloride parameter:** | Parameter name holding chloride in mg/l | empty (auto-detected) |
| **HCO3, Alcalinity parameter:** | Parameter name holding alkalinity | empty (auto-detected) |
| **SO4, Sulfate parameter:** | Parameter name holding sulphate | empty (auto-detected) |
| **Na, Natrium parameter:** | Parameter name holding sodium | empty (auto-detected) |
| **K, Potassium parameter:** | Parameter name holding potassium | empty (auto-detected) |
| **Ca, Calcium parameter:** | Parameter name holding calcium | empty (auto-detected) |
| **Mg, Magnesium parameter:** | Parameter name holding magnesium | empty (auto-detected) |
| **Markers unique for:** | How markers and legend entries are assigned: `obsid`, `type` (from `obs_points.type`), `date_time`, `obsid but no legend` (a marker per obsid, but no legend — useful with many points), or `simple marker` (one black circle for everything) | `type` |

A parameter field left empty is filled in by pattern matching on the parameter name, case insensitively:

| Ion | Matches a parameter name containing |
|---|---|
| Cl | `klorid` or `chloride` |
| HCO₃ | `alkalinitet` or `alcalinity` |
| SO₄ | `sulfat` or `sulphat` |
| Na | `natrium` |
| K | `kalium` or `potassium` |
| Ca | `kalcium` or `calcium` |
| Mg | `magnesium` |

That covers Swedish and English parameter names as they are usually written. Anything else — an abbreviation such as `Cl`, or a lab's own coding — has to be typed into the field, because the pattern will not match it.

**Notes and messages.**

- The tab's own info text spells out the assumption: *"This feature assumes your water quality data is stored in a table "w_qual_lab" as in a midvatten default database. The parameters for piper diagrams must be given in mg/l and with the parameter names exactly as selected above."*
- **Right-click** a point in the diagram and two dotted red lines are drawn from it down to the two ternary plots, showing which cation and anion composition it corresponds to. Moving the pointer back into the figure clears them.
- Selection is checked before the tool starts. With nothing selected the message bar says *"Error, select at least one object in the qgis layer!"* and *"Error, you have to select some features!"*; if the active layer has no `obsid` field, *"Select a layer that has a 'obsid' field first."*; with no layer active at all, *"Error, you have to select a relevant layer!"*.
- An empty diagram almost always means the parameter names do not match: check the **Piper** tab against the parameter values actually in `w_qual_lab`.
- Marker shapes and colours cycle through a fixed set, so with many distinct obsids or dates the same marker eventually comes round again.

**Data written.** None — this tool only reads.
