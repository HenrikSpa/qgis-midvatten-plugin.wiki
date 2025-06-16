# This is the wiki for _Midvatten plugin for QGIS_!

NOTE: This is as of 2025-05-16 the official and maintained repository for the Midvatten plugin. The previous repository is no longer maintained (https://github.com/jkall/qgis-midvatten-plugin).

The plugin is intended to be a toolset that makes [QGIS](http://www.qgis.org/) an interface for editing/viewing hydrogeological observational data (drillings, water levels, seismic data etc). Observational data is stored in a spatial-enabled [SQLite](http://www.sqlite.org/) database (i.e. [spatialite](http://www.gaia-gis.it/gaia-sins/)) or a PostgreSQL database with PostGIS extension.

Read about the
[features here](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Features). Instructions for [usage](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/usage) are also found on this wiki, and so is a (somewhat outdated)  [tutorial](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Tutorial).

Some of the available features:  
![img](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/feature_image.png)
[(Higher res. image)](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/feature_image.png?attredirects=0)


## Get help and help others
Unfortunately we have no resources to support individual users for free, it is far beyond our resources. Instead, try to ask your questions (and give your answers) at [gis.stackexchange](http://gis.stackexchange.com/search?q=midvatten). [gis.stackexchange](http://gis.stackexchange.com/search?q=midvatten) is probably also a good place to ask questions if you are uncertain if your problem is actually related to Midvatten plugin, QGIS or some other plugin involved in your workflow.

If you encountered a bug in Midvatten plugin, then please give a full description of your problem, including screen shots etc and report [here](https://github.com/henrikspa/qgis-midvatten-plugin/issues?state=open)

If your problem is related to QGIS or the QGIS2threejs plugin, then use the corresponding bug trackers [here](https://hub.qgis.org/projects/quantum-gis/issues) and [here](https://github.com/minorua/Qgis2threejs/issues).

More information about development of plugin is found [here](https://github.com/henrikspa/qgis-midvatten-plugin/wiki#development-of-the-plugin)

## Current status of the plugin

### QGIS >= 3.34.6

Version 1.8.1 is now released with some new features and improvements.

See [Version 1.8.1](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Release-announcements#version-181) changelog.

### QGIS >= 3.22.0

Version 1.7.0 is now released with some new features and improvements.

See [Version 1.7.0](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Release-announcements#version-170) changelog.

### QGIS >= 3.16.0 and < 3.22.0

Version 1.6.10 is now released with some new features and improvements.

* Fixes bug where obs_points and obs_lines were not editable, and more.

See [Version 1.6.10](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Release-announcements#version-1610) changelog.

### QGIS >= 3.4.5 and < 3.16.0

Version 1.6.9 and below.

### QGIS 2.18 

A stable version is found in repository

___Shortcut for Load default db-layers to qgis not working___ 

The fix:
1) Open Settings > Configure shortcuts ...
2) Make sure the button F7 is only used for Load default db-layers to qgis. (Select other rows with F7 and press "Set none".

## Licensing and conditions for using the plugin
Midvatten plugin for QGIS is developed at [Midvatten AB](http://www.midvatten.se/?page=foretaget&lang=en), a small consultancy company, as our own toolset for working with hydrogeological observational data. We released the toolset under the terms of the GNU GPL License v2, free for you to use. 

## Development of the plugin
The plugin is developed and maintained to fulfill our own needs and completely dependent on our own projects being able to cover the development costs.

There is now a short development guide if anyone wants to contribute with new features or fixes, see [development guide](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Development-guide).

## Plugin development on request
If you have a specific bug you want to be fixed or a special feature you want to add, please contact us for a discussion about possibilities and costs.

Also, the documentation (primarily theses wiki pages) needs to be updated but we will need some funding to keep up with all the documentation. Contact us for a discussion on how to support.

Last but not least. The plugin is released under GNU GPL v2 so please feel free to clone this github repo, fix bugs and add your own features. Contributions are welcome!