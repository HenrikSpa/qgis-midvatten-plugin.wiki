A small fictional groundwater investigation site in Dalarna, Sweden (EPSG:3006). The same data is used for every figure in this wiki and for the [[Getting-started]] tutorial.

**Download:** [midvatten_tutorial_data_2.0.0.zip](https://raw.githubusercontent.com/wiki/HenrikSpa/qgis-midvatten-plugin/tutorial_data/midvatten_tutorial_data_2.0.0.zip) (no login required). Unpack it somewhere convenient before starting.

| Path | What | Used by |
|---|---|---|
| `tutorial.sqlite` | Ready-made Midvatten database (schema 1.11.1) with everything below already imported | Explore any feature immediately |
| `midvatten_tutorial.qgz` | QGIS project with the default layers and the DEM | Open, then select `tutorial.sqlite` in the Settings dock |
| `csv/*.csv` | One CSV per populated table, in the general CSV import format. Each file keeps the delimiter of its 2016 source, so `obs_lines.csv`, `w_flow.csv`, `meteo.csv`, `seismic_data.csv` and `vlf_data.csv` are semicolon-separated and the rest comma-separated | [[Import-data]] |
| `logger/OW100_diveroffice.MON` | Diver-Office water level file (serial V1234) | Logger import, format **DiverOffice** |
| `logger/BARO1_diveroffice_baro.MON` | Diver-Office barometer file | Logger import, format **DiverOffice Baro** → `meteo` |
| `logger/PW1001_levelogger.csv` | Solinst Levelogger export | Logger import, format **Levelogger** |
| `logger/PW1002_hobo.csv` | HOBO temperature export | Logger import, format **Hobo** |
| `lab/interlab4_tutorial.lab` | Laboratory report in Interlab 4 format (UTF-16); one sample site is unknown on purpose | Interlab4 import, *Assign obsids* |
| `fieldlogger/fieldlogger_tutorial.csv` | Field observations in FieldLogger format | FieldLogger import |
| `tem/tem_vlf02.csv` | Synthetic TEM inversion along line `vlf02` | Section plot, TEM |
| `images/profile_vlf02.png` | Synthetic resistivity image for `vlf02` | Section plot, Images |
| `dem/dem_3006.tif` | Synthetic ground surface | Section plot, DEM |

The source observations were collected 2009–2013 and anonymised; logger and geophysics files are synthesized from them. Licence: CC BY 4.0, Midvatten AB. Rebuild with `tools/tutorial_data/build.py` (see [[Development-guide]]).
