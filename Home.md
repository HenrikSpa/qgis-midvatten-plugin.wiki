# Midvatten plugin for QGIS

> **Note:** As of 2025-05-16 this is the official and maintained repository for the Midvatten plugin (forked from https://github.com/jkall/qgis-midvatten-plugin).

The plugin is a toolset that makes [QGIS](http://www.qgis.org/) an interface for editing and viewing hydrogeological observational data (drillings, water levels, seismic data, etc.). Observational data is stored in a spatial-enabled [SQLite](http://www.sqlite.org/) database ([SpatiaLite](http://www.gaia-gis.it/gaia-sins/)) or in a PostgreSQL database with the PostGIS extension.

Read about the [features](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Features), browse the [usage guide](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/usage), or check [installation instructions](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Installation).

Some of the available features:
![Feature overview](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/feature_image.png)

---

## Current release

### 1.9.0 — QGIS 3.40 and later

1.9.0 is a major release with significant new features, a refactored database schema, and support for QGIS 3.40–4.x and Qt6. Databases created with 1.x must be migrated once; see [Installation](Installation#upgrading-a-1x-database).

Key additions in 1.9.0:
- **Unified logger import** — DiverOffice, Levelogger, and HOBO files are imported through a single dialog. Instrument serial numbers are recorded automatically.
- **Logger series metadata** — New `w_logger_series` table separates logger metadata from time series data.
- **Well screen data** — New `screen` and `zz_screen_plots` tables; screen overlay in Section Plot.
- **LoggerEditor** — Reference subplot panel, multicursor crosshair, and cartesian-product filter for reference series.
- **Interlab4 import** — Bulk observation ID assignment; destination toggle between `w_qual_lab` and `s_qual_lab`.
- **PostGIS schema support** — Configurable database schema for PostgreSQL deployments.
- **Qt6 / QGIS 4.x** — Full support alongside Qt5 / QGIS 3.40+.

See the full [release announcements](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Release-announcements) for the complete changelog.

---

## Get help

The best place for questions is [GIS StackExchange](http://gis.stackexchange.com/search?q=midvatten).

Found a bug? Report it with screenshots and a description at the [issue tracker](https://github.com/henrikspa/qgis-midvatten-plugin/issues?state=open).

For QGIS or QGIS2threejs issues, use the [QGIS issue tracker](https://github.com/qgis/QGIS/issues) or the [QGIS2threejs tracker](https://github.com/minorua/Qgis2threejs/issues).

---

## Licensing

Midvatten plugin is developed at [Midvatten AB](http://www.midvatten.se/?page=foretaget&lang=en) as an in-house toolset for hydrogeological observational data management. It is released under the [GNU GPL v2](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html) license.

## Development

The plugin is maintained to fulfill our own project needs. A [development guide](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Development-guide) is available for contributors. Contributions are welcome — feel free to fork, fix bugs, and add features.

If you need a specific feature or bug fix, contact us to discuss possibilities and costs.

---

## Users on older versions

If you are running Midvatten plugin v1.x, see the [v1.x Legacy Documentation](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Legacy-Documentation) for the archived wiki pages.

| QGIS version | Plugin version |
|---|---|
| QGIS ≥ 3.40 (Qt5 or Qt6, incl. QGIS 4.x) | **1.9.0** (this wiki) |
| QGIS ≥ 3.34 | v1.8.1 |
| QGIS ≥ 3.22 | v1.7.0 |
| QGIS ≥ 3.16 | v1.6.10 |
| QGIS ≥ 3.4.5 | v1.6.9 and earlier |
