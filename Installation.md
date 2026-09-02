# Installation

## Requirements

| Requirement | Notes |
|---|---|
| QGIS | ≥ 3.40, including QGIS 4.x, on Qt5 or Qt6 builds |
| Python packages | `numpy`, `pandas`, `matplotlib` — installed automatically by the `qpip` plugin dependency the first time you start Midvatten. A qpip dialog appears asking to install them; leave the preselected **Install `<package>`** actions and press **OK** once, and it will not ask again — see [Python packages and the qpip helper](Installation#python-packages-and-the-qpip-helper). |
| `psycopg2` | Used for PostgreSQL/PostGIS connections; already included in the official QGIS installers (OSGeo4W, macOS bundle, Linux distribution packages), so there is nothing to install. Midvatten runs with SpatiaLite-only databases without it. |

## Python packages and the qpip helper

### Why Midvatten needs qpip

Midvatten imports `numpy`, `pandas` and `matplotlib`, listed in its `requirements.txt`. QGIS does not ship these by default. Midvatten's `metadata.txt` declares `plugin_dependencies=qpip`, so the QGIS Plugin Manager offers to install the separate `qpip` plugin ("PIP dependencies manager for QGIS plugins") alongside Midvatten. qpip does not install QGIS itself, does not need administrator rights and does not touch your system Python — it only manages packages inside the QGIS profile. If you decline it, Midvatten cannot import pandas/matplotlib on an installation that lacks them and fails to load.

### What happens on first start

On QGIS startup, and whenever a plugin is installed, qpip compares each active plugin's `requirements.txt` against the packages already importable. If something is missing, its **QPIP - Python dependency manager** dialog opens, listing one row per package with an action drop-down offering **Install `<package>`** (preselected for missing packages) or **Do nothing**, plus **Ignore all** and **Default actions** buttons and two checkboxes, **Run QPIP on startup** and **Run QPIP on plugin activation**. Leave the defaults and press **OK** to install `numpy`, `pandas` and `matplotlib`. If your copy of the plugin still lists `psycopg2` in the qpip dialog, set that row to **Do nothing** — QGIS already provides it.

### Where the packages are installed

qpip installs into the QGIS user profile, under `python/dependencies/<python version>/`, and adds that folder to `sys.path` on every start. Nothing is written to the system Python, and no administrator rights are needed. Deleting that folder (or the profile) removes the packages; qpip reinstalls them the next time it finds one missing.

### If the install fails

qpip runs `python -m pip install <packages> --target <profile>/python/dependencies/<version> --upgrade` with a progress dialog. On success the message bar reports "… succeeded". On failure it shows a **Command failed** box — "Encountered an error while installing N requirements !" — whose details hold the pip output; common causes are no internet access to PyPI (behind a corporate proxy, set `HTTPS_PROXY` so pip can reach it) or a Python without `pip` available. If a package was already installed under a different version, qpip instead asks "Restart QGIS Now?" — accept it, since QGIS only registers new packages after a restart.

### Installing the packages yourself instead

If you would rather not use qpip, install the same packages with the Python QGIS uses, then qpip will find nothing missing and stay silent:

- **Windows (OSGeo4W)**: open the **OSGeo4W Shell** and run `python -m pip install numpy pandas matplotlib`.
- **Debian/Ubuntu**: `apt install python3-numpy python3-pandas python3-matplotlib`.
- **macOS (QGIS.app)**: `/Applications/QGIS.app/Contents/MacOS/bin/python3 -m pip install numpy pandas matplotlib`.

psycopg2 is part of QGIS itself; if a custom QGIS build lacks it, install it with the platform's package manager (`python3-psycopg2` on Debian/Ubuntu, `python3-psycopg2` in the OSGeo4W installer).

## Install from the plugin repository

1. In QGIS, open **Plugins ▸ Manage and Install Plugins…**
2. Open the **Settings** tab and tick **Show also Experimental Plugins**. Midvatten 2.0.0 is published as an experimental plugin (see [Why 2.0.0 is marked experimental](#why-200-is-marked-experimental) below), so it is hidden from the plugin list until this is enabled.
3. Search for **Midvatten** and click **Install Plugin**.
4. On first start, a `qpip` dialog offers to install `numpy`, `pandas` and `matplotlib` — leave the preselected actions and press **OK**. See [Python packages and the qpip helper](Installation#python-packages-and-the-qpip-helper).

## Why 2.0.0 is marked experimental

Version 2.0.0 changed the frontend, the backend and the database schema enough to break third-party code built against Midvatten 1.x, so it is published with the `experimental` flag while that surface settles. Version 2.1 is planned to drop the flag once it has proven stable.

"Experimental" here is a compatibility label, not a statement about data safety — it does not mean unstable data handling. The database migration paths from 1.x are documented and supported; see [Upgrading a 1.x database](#upgrading-a-1x-database) below.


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

Midvatten 2.0.0 supports both Qt5 and Qt6 builds of QGIS, including QGIS 4.x. If you hit a Qt6-specific problem, report it on the [issue tracker](https://github.com/henrikspa/qgis-midvatten-plugin/issues?state=open).
