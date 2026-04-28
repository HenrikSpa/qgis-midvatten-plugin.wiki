# Installation

## Requirements

| Requirement | Version |
|---|---|
| QGIS | 3.40 or later (QGIS 4.x supported) |
| Python packages | numpy, pandas, matplotlib (installed automatically) |

---

## Install QGIS

Download and install QGIS from [qgis.org](https://qgis.org/download/).

- **Windows**: Use the OSGeo4W network installer (recommended) or the standalone installer.
- **Linux/macOS**: Use your package manager or the installers from qgis.org.

---

## Install the Midvatten plugin

### From the QGIS Plugin Repository (recommended)

1. In QGIS, open **Plugins → Manage and Install Plugins...**
2. Search for **Midvatten**
3. Click **Install Plugin**

QGIS will install the plugin and its Python dependencies (numpy, pandas, matplotlib) automatically via the bundled `qpip` dependency manager. If prompted, allow the dependency installation to proceed.

### Manual installation (advanced)

1. Download the plugin ZIP from the [GitHub releases page](https://github.com/henrikspa/qgis-midvatten-plugin/releases) or by cloning the repository.
2. In QGIS, open **Plugins → Manage and Install Plugins... → Install from ZIP**
3. Select the downloaded ZIP file and click **Install Plugin**.
4. Install Python dependencies manually if needed:
   ```
   pip install numpy pandas matplotlib
   ```
   On Windows with OSGeo4W, use the OSGeo4W Shell:
   ```
   py3_env
   python -m pip install pandas matplotlib
   ```

---

## Upgrading from v1.x

If you have an existing Midvatten v1.x database, it must be upgraded after installing v2.0:

1. Open your project in QGIS with the Midvatten plugin active.
2. Select **Midvatten → Database Management → Upgrade database**.
3. Follow the on-screen instructions.

> **Figure needed** — `images/upgrade_database_dialog.png`
> _Show the Upgrade database dialog (or confirmation message) after selecting the menu item. Should display a message about what will be upgraded._

The upgrade migrates logger metadata from `w_levels_logger` to the new `w_logger_series` table and adds the `screen` and `zz_screen_plots` tables.

---

## Verify installation

After installation:

1. Restart QGIS.
2. Open **Plugins → Manage and Install Plugins...** and confirm Midvatten is listed as installed.
3. The **Midvatten** menu should appear in the QGIS menu bar.
4. Press **F6** to open the Midvatten Settings panel and confirm it opens.
