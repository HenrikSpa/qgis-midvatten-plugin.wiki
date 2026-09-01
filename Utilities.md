# 7. Utilities

**Midvatten → Utilities**

---

## Prepare layers for QGIS2threejs plugin to create a 3D borehole visualisation

**Midvatten → Utilities → Prepare 3D-data for QGIS2threejs plugin**

1. Select **Midvatten → Utilities → Prepare 3D-data for Qgis2threejs plugin**
2. A new layer group **stratigraphy_layers_for_qgis2threejs** is added to the QGIS layer panel:

> **Figure needed** — `images/qgis2threejs_layers.png`
> _Show the QGIS layer panel with the stratigraphy_layers_for_qgis2threejs group expanded, listing the strat_obs_p and strat_* layers._

![Qgis2threejs layers](images/qgis2threejs_layers.png)

3. These layers are spatial views created in the Midvatten database. Running the tool again removes and re-creates them.
4. Start the QGIS2threejs plugin and configure layers:

> **Figure needed** — `images/qgis2threejs_settings_no1.png`
> _Show QGIS2threejs plugin settings for the strat_obs_p_for_qgis2threejs layer._

   - Select the **strat_obs_p_for_qgsi2threejs** layer with settings like those in the image above.
   - Select each of the **strat_*** layers in the group with settings as below:

> **Figure needed** — `images/qgis2threejs_settings_no2.png`
> _Show QGIS2threejs plugin settings for one of the strat_ layers._

5. Click **Run**. You should see a 3D borehole visualisation (also select one or more DEMs):

![Qgis2threejs result](images/qgis2threejs_midv_plugin_example.png)

---

## Load data domain tables into QGIS

**Midvatten → Utilities → Load data domain tables into QGIS**

Loads all `zz_*` lookup/dictionary tables from the database as QGIS layers, grouped under **Midvatten_data_domains** in the layer panel.

> **Figure needed** — `images/utilities_load_data_domains.png`
> _Show the QGIS layer panel with the Midvatten_data_domains group expanded, listing the zz_strat, zz_capacity, zz_screen_plots, etc. tables._

![Load data domains](images/utilities_load_data_domains.png)

Use this to inspect or edit domain values directly in QGIS. See [[Data Domains (Dictionaries)|Data-domains]] for more information.

---

## Calculate database table row counts

**Midvatten → Utilities → Calculate database table row**

Calculates the number of rows in every table in the active database and prints the results to the QGIS Log Messages Panel.

---

## List of values from selected features

**Midvatten → Utilities → List of values from selected features**

Extracts and lists the values of a chosen column from the currently selected features in the active QGIS layer. Useful for capturing a set of obsids or other identifiers from a map selection, for use in filters or other tools.
