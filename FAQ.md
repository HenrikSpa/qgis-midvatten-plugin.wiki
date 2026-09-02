# FAQ

### The attribute table shows only 100 rows

SpatiaLite caches layer feature counts, and a missing statistics row makes QGIS cap the attribute table at 100. Run **Midvatten ▸ Database management ▸ Fix 100-row attribute-table cap (refresh SpatiaLite layer statistics)**. This applies to SpatiaLite databases only; PostGIS is not affected.

### "Database in use" with Retry / Cancel during logger import

Another program — QGIS itself, DB Browser for SQLite, or another Midvatten instance — has the SpatiaLite file open. Close it, then click **Retry**; **Cancel** aborts the import cleanly.

### The timezone prompt on logger import

The **Identify and change UTC offset** control on the DiverOffice / DiverOffice Baro import sections identifies the UTC offset recorded in the file and lets you convert it to a different one on import. HOBO files use a separate timezone converter instead, since HOBO does not embed a UTC offset the same way.

### I get "PostgreSQL support requires the python package psycopg2 …"

Only PostgreSQL/PostGIS connections need `psycopg2`; SpatiaLite-only use does not. On Linux, run `pip install psycopg2-binary` rather than `pip install psycopg2`: the `-binary` package ships prebuilt wheels and so needs no compiler or PostgreSQL development headers. On Windows, do not use pip at all — the OSGeo4W installer provides psycopg2 as a package you can select there. Restart QGIS afterwards.

### The qpip dialog appears on first start

Midvatten depends on `numpy`, `pandas` and `matplotlib`, which the bundled `qpip` dependency manager installs for you. Leave the defaults and press **OK** once; qpip will not ask again once the packages are present. If the install instead shows a **Command failed** box, see [Python packages and the qpip helper](Installation#python-packages-and-the-qpip-helper) for causes (no internet access to PyPI, a proxy, or a Python without `pip`) and how to install the packages yourself.

### Why do selection warnings appear in the message bar instead of a popup?

Status and no-selection outcomes — for example "Select at least one object in the layer first." — now appear in the QGIS message bar instead of a popup dialog. For full details and tracebacks, open **View ▸ Panels ▸ Log Messages ▸ Midvatten**.

### Duplicate timestamps in LoggerEditor

A banner and red period markers show where duplicate timestamps remain in the selected obsid's data. Use **Resolve duplicate timestamps** to bulk-remove redundant copies within the selected period; duplicates no longer crash Save, and all changes are undoable.

### Section plot shows no screens

The screen overlay needs matching rows in the `screen` table for the obsid (with `diam_inner`/`diam_outer`), and a style row in `zz_screen_plots` to control how it is drawn. See [[Database-tables]].

### Links to the old numbered wiki pages don't work

The wiki was reorganized for 1.9.0; the old numbered pages (for example `1.-Getting-started`) now redirect to their renamed replacements. Update your bookmarks to the new page names, or see [[Legacy-documentation]] for the archived 1.x wiki.
