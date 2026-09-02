# Installation

## Requirements

| Requirement | Notes |
|---|---|
| QGIS | ≥ 3.40, including QGIS 4.x, on Qt5 or Qt6 builds |
| Python packages | `numpy`, `pandas`, `matplotlib` — installed automatically by the `qpip` plugin dependency the first time you start Midvatten. A qpip dialog appears asking to install them; leave the preselected **Install `<package>`** actions and press **OK** once, and it will not ask again — see [Python packages and the qpip helper](Installation#python-packages-and-the-qpip-helper). |
| `psycopg2` | Only needed if you connect to PostgreSQL/PostGIS databases. Midvatten runs with SpatiaLite-only databases without it. |

## Python packages and the qpip helper

### Why Midvatten needs qpip

Midvatten imports `numpy`, `pandas` and `matplotlib`, and its `requirements.txt` also lists `psycopg2` for PostgreSQL/PostGIS support. QGIS does not ship these by default. Midvatten's `metadata.txt` declares `plugin_dependencies=qpip`, so the QGIS Plugin Manager offers to install the separate `qpip` plugin ("PIP dependencies manager for QGIS plugins") alongside Midvatten. qpip does not install QGIS itself, does not need administrator rights and does not touch your system Python — it only manages packages inside the QGIS profile. If you decline it, Midvatten cannot import pandas/matplotlib on an installation that lacks them and fails to load.

### What happens on first start

On QGIS startup, and whenever a plugin is installed, qpip compares each active plugin's `requirements.txt` against the packages already importable. If something is missing, its **QPIP - Python dependency manager** dialog opens, listing one row per package with an action drop-down offering **Install `<package>`** (preselected for missing packages) or **Do nothing**, plus **Ignore all** and **Default actions** buttons and two checkboxes, **Run QPIP on startup** and **Run QPIP on plugin activation**. Leave the defaults and press **OK** to install `numpy`, `pandas` and `matplotlib`. If you only use SpatiaLite databases, set the `psycopg2` row's drop-down to **Do nothing** before pressing **OK**, instead of installing it.

### Where the packages are installed

qpip installs into the QGIS user profile, under `python/dependencies/<python version>/`, and adds that folder to `sys.path` on every start. Nothing is written to the system Python, and no administrator rights are needed. Deleting that folder (or the profile) removes the packages; qpip reinstalls them the next time it finds one missing.

### If the install fails

qpip runs `python -m pip install <packages> --target <profile>/python/dependencies/<version> --upgrade` with a progress dialog. On success the message bar reports "… succeeded". On failure it shows a **Command failed** box — "Encountered an error while installing N requirements !" — whose details hold the pip output; common causes are no internet access to PyPI (behind a corporate proxy, set `HTTPS_PROXY` so pip can reach it) or a Python without `pip` available. If a package was already installed under a different version, qpip instead asks "Restart QGIS Now?" — accept it, since QGIS only registers new packages after a restart.

### Installing the packages yourself instead

If you would rather not use qpip, install the same packages with the Python QGIS uses, then qpip will find nothing missing and stay silent:

- **Windows (OSGeo4W)**: open the **OSGeo4W Shell** and run `python -m pip install numpy pandas matplotlib`.
- **Debian/Ubuntu**: `apt install python3-numpy python3-pandas python3-matplotlib`.
- **macOS (QGIS.app)**: `/Applications/QGIS.app/Contents/MacOS/bin/python3 -m pip install numpy pandas matplotlib`.

Add psycopg2 to any of these only if you connect to PostgreSQL/PostGIS. On Linux use `pip install psycopg2-binary`, not `pip install psycopg2` — the `-binary` package ships prebuilt wheels and so needs no compiler or PostgreSQL development headers. On Windows, skip pip entirely: the OSGeo4W installer provides psycopg2 as a package you can select there.

## Install from the plugin repository

1. In QGIS, open **Plugins ▸ Manage and Install Plugins…**
2. Search for **Midvatten** and click **Install Plugin**.
3. On first start, a `qpip` dialog offers to install `numpy`, `pandas` and `matplotlib` — leave the preselected actions and press **OK**. See [Python packages and the qpip helper](Installation#python-packages-and-the-qpip-helper).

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
