There are a number of tables in the database beginning with "zz_" which are used as data domains for both the database and also for some plugin features. 

The domains can be loaded into QGIS for inspection and editing by selecting "Midvatten - Utilities - Load data domains into QGIS"

## Data domains as constraints for values in the database

For plugin version 1.4 this contains tables _zz_flowtype_, _zz_meteoparam_, _zz_staff_.

Some tables use _zz_-tables as foreign key tables. The purpose is to keep words meaning the same thing from diverting (ex: reduce risk of "Momflow" in table _w_flow_ column _flowtype_ diverting into "Momflow", "momflow", "momflow ").

In version 1.4 this constraint is only semi-implemented. When inserting/changing values manually while editing in QGis, the constraint will activate and the user have to update the corresponding zz-table first. But when using any of the import features in Midvatten plugin, the zz-tables will be updated automatically with required values.

## Data domains as dictionaries for specific features in Midvatten plugin
### Data domains as legends for stratigraphy and section plot

__zz_capacity and zz_capacity_plots__

The table _zz_capacity_plots_ sets the color for each capacity value in _zz_capacity_ which is used in stratigraphy plots.

The table _zz_capacity_ contains capacity values and an explanation which should correspond to the capacity values in table _stratigraphy_.


__zz_strat and zz_stratigraphy_plots__

The table _zz_stratigraphy_plots_ sets the colors and symbols for categorized strata values (soil type) which is used in section and stratigraphy plots.

The table _zz_strat_ is used to categorize synonyms of soil types into a single soil type to use in _zz_stratigraphy_plots_. For example both "coarse gravel" and "cgr" could both be categorized as "coarce gravel" to be represented by the same symbology in _zz_stratigraphy_plots_.
