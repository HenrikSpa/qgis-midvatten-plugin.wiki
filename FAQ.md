# FAQ

### I cannot find Midvatten in the Plugin Manager

Version 2.0.0 is published as an experimental plugin, so it is hidden by default. In **Plugins ▸ Manage and Install Plugins…**, open the **Settings** tab and tick **Show also Experimental Plugins**, then search for **Midvatten** — see [Installation](Installation#install-from-the-plugin-repository).

### The attribute table shows only 100 rows

SpatiaLite caches layer feature counts, and a missing statistics row makes QGIS cap the attribute table at 100. Run **Midvatten ▸ Database management ▸ Fix 100-row attribute-table cap (refresh SpatiaLite layer statistics)**. This applies to SpatiaLite databases only; PostGIS is not affected.

### "Database in use" with Retry / Cancel during logger import

Another program — QGIS itself, DB Browser for SQLite, or another Midvatten instance — has the SpatiaLite file open. Close it, then click **Retry**; **Cancel** aborts the import cleanly.

### The timezone prompt on logger import

The **Identify and change UTC offset** control on the DiverOffice / DiverOffice Baro import sections identifies the UTC offset recorded in the file and lets you convert it to a different one on import. HOBO files use a separate timezone converter instead, since HOBO does not embed a UTC offset the same way.

### I get "PostgreSQL support requires the python package psycopg2 …"

This message appears only when QGIS's own Python cannot import `psycopg2`. Official QGIS installers (OSGeo4W on Windows, the macOS bundle, and Linux distribution packages) always include it, so the usual causes are a custom or minimal QGIS build, or a broken profile. Fix it by installing `python3-psycopg2` with the platform's package manager — not with `pip` — for example `apt install python3-psycopg2` on Debian/Ubuntu, or by re-running the OSGeo4W installer and selecting the `python3-psycopg2` package on Windows. Restart QGIS afterwards.

### The qpip dialog appears on first start

Midvatten depends on `numpy`, `pandas` and `matplotlib`, which the bundled `qpip` dependency manager installs for you. Leave the defaults and press **OK** once; qpip will not ask again once the packages are present. If the install instead shows a **Command failed** box, see [Python packages and the qpip helper](Installation#python-packages-and-the-qpip-helper) for causes (no internet access to PyPI, a proxy, or a Python without `pip`) and how to install the packages yourself.

### Why do selection warnings appear in the message bar instead of a popup?

Status and no-selection outcomes — for example "Select at least one object in the layer first." — now appear in the QGIS message bar instead of a popup dialog. For full details and tracebacks, open **View ▸ Panels ▸ Log Messages ▸ Midvatten**.

### Duplicate timestamps in LoggerEditor

A banner and red period markers show where duplicate timestamps remain in the selected obsid's data. Use **Resolve duplicate timestamps** to bulk-remove redundant copies within the selected period; duplicates no longer crash Save, and all changes are undoable.

### Section plot shows no screens

The screen overlay needs matching rows in the `screen` table for the obsid (with `diam_inner`/`diam_outer`), and a style row in `zz_screen_plots` to control how it is drawn. See [[Database-tables]].

### Links to the old numbered wiki pages don't work

The wiki was reorganized for 2.0.0; the old numbered pages (for example `1.-Getting-started`) now redirect to their renamed replacements. Update your bookmarks to the new page names, or see [[Legacy-documentation]] for the archived 1.x wiki.
