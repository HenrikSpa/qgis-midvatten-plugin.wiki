# Installation

## Requirements

| Requirement | Notes |
|---|---|
| QGIS | ≥ 3.40, including QGIS 4.x, on Qt5 or Qt6 builds |
| Python packages | `numpy`, `pandas`, `matplotlib` — installed automatically by the `qpip` plugin dependency the first time you start Midvatten. A qpip dialog appears asking to install them; click **Install** once, and it will not ask again. |
| `psycopg2` | Only needed if you connect to PostgreSQL/PostGIS databases. Midvatten runs with SpatiaLite-only databases without it. |

## Install from the plugin repository

1. In QGIS, open **Plugins ▸ Manage and Install Plugins…**
2. Search for **Midvatten** and click **Install Plugin**.
3. On first start, a `qpip` dialog offers to install `numpy`, `pandas` and `matplotlib` — click **Install**.

## Install from zip

1. Download the plugin zip from the [releases page](https://github.com/henrikspa/qgis-midvatten-plugin/releases) or by cloning the repository.
2. In QGIS, open **Plugins ▸ Manage and Install Plugins… ▸ Install from ZIP**, select the file, and click **Install Plugin**.
3. If the `qpip` dialog does not appear, install the Python packages manually:
   ```
   pip install numpy pandas matplotlib
   ```
   On Windows with OSGeo4W, run this from the OSGeo4W Shell:
   ```
   py3_env
   python -m pip install numpy pandas matplotlib
   ```

## Upgrade the plugin

Upgrading through **Plugins ▸ Manage and Install Plugins…** replaces the plugin code only; it does not touch your database. If you are moving from a Midvatten 1.x database, migrate it once as described below before using it with this release.

## Upgrading a 1.x database

### SpatiaLite

Run **Midvatten ▸ Export data from database ▸ Export to another spatialite database** with all features selected. The new file is created on schema 1.11.1, and the old `w_levels_logger.source` values become one `w_logger_series` row per obsid and source, described as `Upgraded from Midv 1.x`.

### PostgreSQL/PostGIS

Run `definitions/upgrade_postgresql_ai_test.sql` from the plugin folder once, as a database owner. It is idempotent, adds `w_logger_series`, the `series_id`/`created_at` columns, the `midv_to_instant()` function and the normalized unique indexes, and de-duplicates readings first. Read the WARNING at the top of the file before running it — it deletes duplicate rows on several tables.

## Qt6 / QGIS 4 notes

Midvatten 1.9.0 supports both Qt5 and Qt6 builds of QGIS, including QGIS 4.x. If you hit a Qt6-specific problem, report it on the [issue tracker](https://github.com/henrikspa/qgis-midvatten-plugin/issues?state=open).
