# v1.x Legacy Documentation

> **You are reading legacy documentation for Midvatten plugin versions 1.x.**
>
> If you are using **version 2.0 or later**, please refer to the [current documentation](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Home).
>
> This archive is preserved for users who cannot yet upgrade.

---

Version 2.0 introduced breaking changes to the database schema, dropped support for QGIS < 3.40, and significantly refactored the import and logging subsystems. The v1.x documentation below covers the last stable 1.x series.

## Archived Pages

| Page | Description |
|---|---|
| [Tutorial (v1.x)](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Tutorial) | Step-by-step tutorial written for QGIS 2.x / plugin v1.1. Concepts still apply but UI has changed. |
| [Legacy database schema (pre-v1.3.3)](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Legacy-database-historical) | Historical database design used before v1.3.3 |
| [Dictionaries pre-v1.4](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/8b.-Dictionaries-pre-v1.4) | Data dictionary structure used before plugin v1.4 |
| [Old import methods (pre-v1.3.10)](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/2b.-old-import-methods) | Import procedures from before the general CSV importer |
| [Release announcements v1.x](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Release-announcements) | Full version history including all v1.x releases |

## What Changed in v2.0

- **Database schema**: New tables `w_logger_series`, `screen`, `zz_screen_plots`, `tem_data`, `profile_images`, `s_qual_lab`, `w_qual_logger`, `spatial_history`. All obsid foreign keys now have `ON DELETE/UPDATE CASCADE` — deleting an observation point permanently deletes all its related data. Existing v1.x databases must be upgraded via **Midvatten → Database → Upgrade database**.
- **Piper diagram**: The old "Piper diagram" (version 1) has been removed. The former "Piper diagram version 2" is now the only version, simply called "Piper diagram".
- **Logger import**: DiverOffice, Levelogger, and HOBO are now imported through a single unified dialog. The old per-format dialogs no longer exist.
- **Logger metadata**: Instrument serial numbers and source identifiers moved from `w_levels_logger` to the new `w_logger_series` table.
- **QGIS version**: Minimum version raised to QGIS 3.40. Qt6 is supported alongside Qt5.
- **PostGIS**: Configurable database schema support added.
