# 5. Plots and reports

**Midvatten → View plot / View report**

---

## Plot stratigraphy

1. Select the layer obs_p_w_strat (or layer obs_points if you know which observation points that have stratigraphy data)
2. Select the observation points you want to be plotted
3. Choose Midvatten - View plots - Plot Stratigraphy (or click the button on the toolbar)

![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/stratigraphy_plots.png)

4. In the result dialog, the user may choose to plot color depending on geology or well capacity ("hydro"). If the values in the stratigraphy table fields "geoshort" and "capacity" are corresponding to the values found in the data domains zz_strat and zz_capacity (described on the page [[data domains/dictionaries|Data-domains]]) then the plotting colors and fill patterns will be as shown in the figure above. The user may also select wether to plot geologic description, comments or no text at all.
5. The colors and patterns in the plot can be changed by updating the fields "color_qt" and "brush_qt" in the data domain tables "zz_strat" and "zz_capacity".*
6. You may also use additional codes for geology and well capacity to represent your local geological conditions. Simply put abbreviations and codes into fields "geoshort" and "hydro" in the stratigraphy table. Then update the data domain tables "zz_strat" and "zz_capacity" correspondingly (fields "geoshort"("strat") and "hydro").*

_*[Here](Utilities#load-data-domains-tables-into-qgis) is description of how to load these data domain tables to QGIS and [[here|Data-domains]] is a description of how they are related to the stratigraphy plot._

## Plot time series of water levels, pH, pumping flow rates etc.

1. Select the table and column for time series plot: Midvatten - Midvatten Settings:
    1. eg Time Series - Table = w_levels, Column = levels_masl, Dot Markers on line

    ![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/time_series_settings_v1_1.png)

    2. or Time Series - Table = w_qual_lab_ph, Column = reading_num
    3. or Time Series - Table = w_levels_logger, Column = level_masl
    4. or Time Series - Table = w_flow, Column = reading **   
2. Select the layer corresponding to the time series, such obs_p_w_lvl, obs_p_w_qual_lab, obs_p_w_flow (not by default) *
3. Choose observation points corresponding to the time series you want to be plotted 
4. Choose Midvatten - View plot - Time Series Plot (or click the button on the toolbar)  

![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/timeseriesplot.png)

_* You can also select the layer obs_points and yourself keep track of which objects that have time series data_
_** Depending on the number of flow meters used and the types of readings taken, it may be necessary to create subsets of this table. _

## Plot data from seismic investigation or vlf measurements in a xy scatter plot 

1. Select the table and column for xy scatter plot: Midvatten - Midvatten Settings: e.g. XY Scatter - Table = seismic_data, x-column = length, y1-columne = bedrock, y2-column = ground 
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/xy_scatter_settings_v1_1.png)
2. Select the layer corresponding to the xy scatter plot data, e.g. for seismic data select obs_lines 
3. Choose objects corresponding to the data you want to be plotted 
4. Choose Midvatten - View plot - Scatter Plot (or click the button on the toolbar)  
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/seismics_plot.png)
 
## Create Piper Diagram

**Midvatten → View plot → Piper diagram**

> **Note**: The old "Piper diagram" (version 1, rectangular layout) has been removed. The former "Piper diagram version 2" is now the only implementation and is simply called **"Piper diagram"**.

The Piper diagram requires that `w_qual_lab` contains the major cation and anion concentrations in mg/l.

### Setup

1. Open **Midvatten Settings (F6) → Tab: Piper diagram** and map your parameter names to the required ions:

> **Figure needed** — `images/piper_settings_v2.png`
> _Show the Piper diagram tab in Midvatten Settings with the Cl, HCO3, SO4, Na+K, Ca, Mg fields filled in with the corresponding parameter strings from the database._

![Piper settings](images/piper_settings_v1_1.png)

   Required ions: **Cl** (chloride), **HCO3** (alkalinity), **SO4** (sulphate), **Na+K** (sodium + potassium), **Ca** (calcium), **Mg** (magnesium)

   If any field is left empty, the plugin attempts automatic detection using these patterns:
   - Chloride: parameter contains `klorid` or `chloride`
   - Alkalinity: contains `alkalinitet` or `alcalinity`
   - Sulphate: contains `sulfat` or `sulphat`
   - Natrium/sodium: contains `natrium`
   - Potassium: contains `kalium` or `potassium`
   - Calcium: contains `kalcium` or `calcium`
   - Magnesium: contains `magnesium`

2. Choose how to differentiate markers using the **Markers unique for** combo: by `obsid`, `type`, or `date_time`.

### Create the plot

1. Select observation points in the layer (using `obs_p_w_qual_lab` is recommended).
2. **Midvatten → View plot → Piper diagram**

![Piper diagram example](images/Piper_types_colored_legend.png)

This feature is intended for quick visual access to water chemistry data, not for final publication-quality reports.

**Hidden feature: extract piper diagram data**

If you want to make your own piper diagram with full control of legend and layout, open the Python Console (**Plugins → Python Console**) before running the Piper diagram. The raw data is printed to the console and can be copied into a spreadsheet:
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/piper_diagram.png)  
[(Higher res. image)](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/piper_diagram.png?attredirects=0)

## Create section plot

**Please note! This feature assumes that projected coordinate reference systems are used (it will not work with tutorial data where CRS=EPSG 4326). It is also highly recommended to use the same Coordinate Reference System (CRS) for both the project and all involved layers.**

New in version 1.6.2:
* New ui for sectionplot. Settings now located in separate tab. The settings tab can be floated and moved also.
* If no section line is selected, Sectionplot now plots like the Stratigraphyplot. (Thanks to Simon O'Connor!)
* Capacity colors can now be used in the same way as Stratigraphyplot. (Thanks to Simon O'Connor!)
* Hydroexplanation (capacity explanation) can now be used as text for layers. (Thanks to Simon O'Connor!)
* Sectionplot can now (hopefully) be maximized. (Thanks to Simon O'Connor!)
* Plotsize now set in template in inches in "rcParams": {"figure.figsize": [6.4, 4.8]} and by checking radiobutton Plotsize: "Fixed".
* Sectionplot can now be used with one obsid. No longer limited to more than one.
* Sectionplot can now be used with only a selected line layer (for plotting DEMS and seismic).
* Removed redraw button. Legend updates automatically when clicking NavigationToolbar Apply button.

1. Activate obs_points layer and the select the observations that you want to be included in section plot  (~~You must select at least two points to get a section plot~~. //Version 1.6.2 and onwards has resolved this issue) 
2. Select any polyline layer that describes your section and select exactly one (1) feature in this layer. ACTIVATE THIS LAYER
    _Please notice: if you want to plot DEM(s) in your profile. This polyline layer and the DEM(s) must have the same CRS._
3. Select Midvatten - View plot - Plot Section (or click the button on the toolbar). Then you get a docked panel with section plot (click image to enlarge):
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/sectionplot_manual.png)
[(Higher res. image)](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/sectionplot_manual.png?attredirects=0)

The image above is from a development version of plugin, the one below shows section plot from version 1.1.12

![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/section_plot_strat_gw_dem_etc.png)  
[(Higher res. image)](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/section_plot_strat_gw_dem_etc.png?attredirects=0)

and the next screendump is a section plot without stratigraphy, good for studying water level profiles:  
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/section_plot_only_gw.png)  
[(Higher res. image)](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/section_plot_only_gw.png?attredirects=0)  


### Modify/update your section plot

The colors and patterns ("hatches") for stratigraphy are defined by the data domain zz_strat which is described on the page [[data domains/dictionaries|Data-domains]]. Update this table to change colors and patterns. 

In the left hand panel there are a few options that may be selected to alter your plot: 

1. Select water level table and dates to be plotted in the section (the plugin will search for first the observations that match the date-time strings, so you may simply write "2014" to get the first water level measurements for year 2014)
2. Select your DEM(s) from the list of visible single band raster layers (with same CRS as the polyline layer and the qgis project) 
3. Check/uncheck "Stratigraphy" check box to hide/show the stratigraphy plot (thus enable a section plot witn only water level or DEM info along the section)
4. Check/uncheck "Labels" check box to hide/show obsid for each observation point
5. Select text to be plotted beside each stratigraphy layer
6. Adjust column width as desired (% of full distance)
7. Indicate Drill stop:
    Type a string corresponding to the drill stop type you want to indicate in your plot 
    this string is compared to the field drillstop in your obs_points table
    you may use % as wild card
    example: %bedrock% 
    ((This is not case sensitive, the sqlite clause is: select where lower(drillstop) like 'yourstringhere'))  
8. Then click "replot"

### Well screen overlay

If your database contains well screen data in the `screen` table, the section plot can display screen intervals for each observation point as an overlay on the borehole columns.

To configure the screen overlay:
1. Open the Section Plot **Settings** tab.
2. Find the **Screens** mode combo and select **Behind** (draw screens behind geology bars) or **On top** (draw them in front).
3. Screen styles (fill colour, hatch pattern, edge colour, line width) are driven by the `zz_screen_plots` lookup table, keyed on the `screenshort` code in the `screen` table.

> **Figure needed** — `images/sectionplot_with_screens_v2.png`
> _Show a section plot with well screen intervals displayed as hatched overlays on the borehole columns. The settings panel should show the Screens mode combo set to "Behind" or "On top"._

### TEM data

The Section Plot can render TEM2Go inversion model data from the `tem_data` table as a colour-mapped cross-section behind or alongside the stratigraphy data.

Settings (in the **TEM** tab of the Section Plot settings dock):

| Control | Description |
|---|---|
| **Inversion model** | Select which inversion model to plot (populated from the `inversion_name` values in `tem_data` for the selected section line) |
| **Colormap** | Any matplotlib colormap (e.g. `viridis`, `jet`, `RdYlBu_r`) |
| **Normalisation** | `log` (logarithmic, suited for resistivity) or `linear` |
| **Shading** | `nearest` (step colour blocks) or `gouraud` (smooth interpolation) |

The plot also draws the **data-fit** curve (model fit vs. measurement). Gaps in the TEM data are handled gracefully in `nearest` mode.

If the `tem_data` table does not exist (older database), the combo shows an upgrade hint.

> **Figure needed** — `images/sectionplot_tem_v2.png`
> _Show a section plot with TEM resistivity data displayed as a coloured cross-section (pcolormesh). The TEM settings tab should be visible with the colormap and normalisation controls._

### Profile images

Background images (e.g. resistivity cross-sections from external software, geophysical interpretation images) can be placed behind the borehole data in the section plot. Images are stored in the `profile_images` table linked to the section line (`obs_lines`).

Settings (in the **Images** tab of the Section Plot settings dock):

| Control | Description |
|---|---|
| **Image** | Select a stored image by its `alias` name |
| **Alpha** | Transparency (0 = fully transparent, 1 = opaque) |
| **Z-order** | Layer order relative to other plot elements |
| **Clip** | Apply pixel-crop values from `profile_images.clip_left_right_top_bottom` before rendering |

The image is stretched to the extent defined in `profile_images.extent_left_right_top_bottom` (metres, relative to the section line).

> **Figure needed** — `images/sectionplot_profile_image_v2.png`
> _Show a section plot with a geophysical interpretation image visible as a background layer. The Images tab should be visible in the settings dock._

### Reverse x-axis

Click the **Reverse x-axis** button in the Section Plot toolbar to flip the horizontal direction of the section. Useful when your profile line direction does not match the natural left-to-right reading direction.

### Detach figure

Click the **Detach figure** button in the toolbar to open the section plot in a standalone floating window. The legend updates automatically when you click the navigation toolbar Apply button.

### Section line name on x-axis

The name of the selected section line feature is shown in the x-axis label.

### Right-click flashes position on section line

Right-clicking anywhere in the section plot flashes the corresponding distance position on the section line in the QGIS map canvas.

**Hidden feature: add seismic data to your plot**

If your selected polyline layer is obs_lines in the Midvatten database and there are some seismic data for the selected polyline feature (stored in the table seismic_data in Midvatten db). Then the corresponding values for "ground" and "bedrock" will be plotted to the section plot. (Make sure your polyline feature direction corresponds to the "length" values in table seismic_data or else your plot will be reversed).

**Grouped water level plots**

(introduced in plugin version 1.5)

Plotted water levels (step 1. above) for the chosen dates can be grouped by adding a list of obsids after the date, ex:
```
YYYY;obsid1;obsid2
XXXX;obsid3;obsid4
```
This is useful for creating separate water level plots for observations of different types, for example surface water and ground water wells.

## Create water quality report

1. select Midvatten - Midvatten Settings - Tab W quality report and make selections according to your data (default settings: Table = w_qual_lab, parameter name = parameter value = reading_txt Analysis)  
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/w_qual_report_settings_v1_1.png)

2. Select the layer obs_p_w_qual_lab
3. Select the obs_points to generate a report
4. Select Midvatten - View report - Water Quality Report (or click the button on the toolbar)
5. The result is displayed in your default internet browser. The table can be highlighted, copied and pasted into Excel or Word  
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/w_qual_report.png)

Notes:
* The report prints one of all values matching the user specified "Unique date_time format". This value is not necessarily the oldest or most recent value of all values matching the format!

## Create compact water quality report

![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/compact_w_qual_report.png)

Feature for exporting water quality from w_qual_lab in a compact format for report attachments spanning multiple report pages.
The feature produces table that is assumed to be copied into a word processor.
Water quality data is sorted by obsid and date_time and split into multiple tables.
Each table contains a user specified number of columns which is chosen with regard to the report page size (A4/A3/landscape/portrait).

The format of each table is hard coded to:  

| obsid | obs1 | obs1 | obs2 |  
| :-------------: | :-------------: | :-------------: | :-------------: |  
| **date_time** | **2018-01-01 11:00** | **2018-01-02 12:00** | **2018-01-01 11:00** | 
| **report** | **0001** | **1002** | **2003** |
| Par1, unit1 | 1.34 | <10 | | 
| Par2, unit2 | | 5.67 | 565 |  

HOWTO:

1. Choose data to be included. This can be done in 3 or more ways:  

   a) Create report for chosen obsids:
Select "Data from selected obsids in sql table" and choose w_qual_lab in the dropdown list. QGIS layer containg the column obsid and select some obsids.  

   b) Create reports with more filters than obsid:
Create an sql view in the database to create a customized filter containing the rows to export. Choose the view from the dropdown list. Then choose obsids in the same way as a) above.

   c) Create reports with more filter than obsid using QGIS database manager:
   Use QGIS database manager to create QGIS layers containg the columns 'obsid', 'date_time', 'report', 'parameter', 'unit', 'reading_txt'.
   Select "Data from selected features in active layer".
   Then select the layer in QGIS layer list and select features in that layer to be used.
   This is similar to step b) above but doesn't create database views.
   !!NOTE!! For some reason, layers created in this way sometimes produces "invalid" features which isn't included in the report. Handle with care!
2. Chose Number of data cols. This sets the maximum number of data columns each table can contain before splitting up into more tables. 
3. Set Rowheader colwidth %. Sets the width of the "Parameter, unit" column..
4. Chose layout for the tables.
   One layout produces one large table with the advantage of being as compact as possible and easier for chaning table settings.
   The other layout produces separate tables, one per page. The advantage is that headers always appear at the top of the page. Disadvantage is that settings for the tables often has to be done manually for each table, which can be time consuming.

   a) Selecting "Page break between tables" produces a layout with one table per report page.  
   b) Selecting deselecting both "Empty row between tables" and "Page break between tables" produces one long table with reocurring headers and no spaces between previous data value and new header.  
   c) Selecting "Empty row between tables" produces same table as in b) but with the string empty_row_between_tables between the tables that can be turned into an empty row using find and replace.  
5. Click "Ok" and copy the tables from the browser into a word processor of choice.

Notes:  

* There seem to be compability issues between this report, Google Chrome and copy/paste to Libre office. Opening the report using Mozilla Firefox worked better.
* The data is extracted from the column 'reading_txt' from the chosen table/layer. 

## Create general observation point report

1. Select the layer obs_points
2. Select one or more obs_point(s)
3. Select Midvatten - View report - General Report (or click the button on the toolbar)
4. The result is displayed in your default internet browser. The table can be highlighted, copied and pasted into Excel or Word.  
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/general_report.png)  
[(Higher res. image)](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/general_report.png?attredirects=0)


## Create customized general observation point report

(introduced in plugin version 1.5)

This report creates a report similar to the general report, but allowes more customization.
The report is useful for creating LibreOffice writer importable tables in an easy way.

Features includes:
* Specify fields to put in the output tables.
* Width of the tables.
* Rounding of float-values.
* Font size of the headers and table items (see notes below).
* Specifying columns for stratigraphy table.
* Include or exclude comments.

1. Select the layer obs_points
2. Select one or more obs_point(s)
3. Select Midvatten - View report - Custom general report to open the gui:

![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/custom_general_report.png)

4. Specify which columns from table obs_points to include in the "Top left metadata table" and "Top right metadata table". See tooltip for information about rounding of values.
5. Specify stratigraphy columns to include in the stratigraphy table in "Stratigraphy columns". See tooltip for information about adjusting column widths. "depth" is a special keyword, see tooltip.
6. Adjust the other settings as needed.
7. Click "Ok" to plot.

Notes:
* Most of the settings show tooltips (by placing mouse pointer over the setting). That explains the setting
* Adjusting fontsizes: The fontsizes are adjustable by setting LibreOffice hmtl-import fontsizes (Tools - Options' - Load/Save - HTML Compatibility'.).
Table text is written as size 1.
Stratigraphy table header is size 2.
The headers above each table is size 3.
The obsid is size 4.
* The settings are saved in the QGis project. They can also be accessed using the button "Update settings from string" and can thus be stored or altered elsewhere.


## Create custom plot

1. Make sure your database is selected in Midvatten settings
2. Select Midvatten - View plot - Custom plots:  

__Custom plot version 1.4__
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/custom_plot_1_4.png)
[(Higher res. image)](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/custom_plot_1_4.png?attredirects=0)

(__Older version of custom__. The referenced features still exists)
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/custom_plot.png)  
[(Higher res. image)](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/custom_plot.png?attredirects=0)

(__Older version of custom__. The referenced features still exists)
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/custom_plot_instruction.png)

In the new window:

a. Using Tab 1 - Tab 3 lets you plot from up to 3 different tables simultaneously, for each "Tab" do:

b. Select Table and columns for x- and y-axis

c. Set up to two filters

d. Select plot type (see note below about frequency plots)

e. If you want discontinuous plots, set step > 0 (in days or the corresponding unit from x-axis column)  

f. Press "Plot chart" - Depending on your selection this may take some time...

g. set titles as you want

h. activate to show legend and grid 

i. normally you would just zoom manually and drag to legend to desired position but this area (i)  lets you fine-tune axis ranges and legend position. whenever all values are set to zero, then there will be autoscaling and legend placement

i2. press the "figure options" button ![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/button_figure_options.png) to change appearance of labels, plots and more (please notice that this might break your date-time format on the xaxis but it will be fixed in next step) 

j. press "Redraw" to update your plot according to selections g.-i. (_and fix the broken xaxis format caused by step i2_)

Notes:
* New in 1.4: Python Pandas features resample and rolling mean can be applied to the plots if pandas is correctly installed (It must be importable by QGis). For linux this is usually as easy as "sudo apt-get install python-pandas". Installing Pandas using Windows is harder but doable and has been discussed a bit here: https://github.com/jkall/qgis-midvatten-plugin/issues/178

### Style-fix dialog

If custom plot templates stop rendering correctly after a matplotlib version upgrade, use the **Style-fix dialog** to repair them:

1. Open a custom plot.
2. Click **Fix plot styles** (or find it under the plot menu).
3. The dialog scans all templates in the database and patches any matplotlib API incompatibilities.
4. Click **Apply** — the repaired templates are written back to the database.

This is needed when upgrading from older matplotlib versions where some style keyword arguments changed.

**Generate frequency plots on-the-fly from pulse counts**

There is an option of plotting frequency on-the-fly from a dataset with pulse counts. This feature is activated if "plot type"="frequency" is selected. Then the selected data series is divided by time step between observations (in seconds) and plotted as a frequency (which is indicated in the legend). Hence you may keep pulses in the database and directly plot them as frequency in Hz. You may also plot water flow, stored as accumulated volume (m3), as average flow (m3/s) directly with help from this feature.
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/custom_plot_frequency.png)  