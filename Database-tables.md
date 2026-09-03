Every table in a Midvatten database, one section per table. The column tables below are generated from a database created by this release, so they are the definitions the plugin actually builds — not a hand-maintained copy.

Reading the columns:

- **Type** is the declared type in `create_db.sql`. SpatiaLite stores these with SQLite's type affinity; PostgreSQL/PostGIS applies them strictly.
- **Constraints** lists `PK` for primary-key columns, `NOT NULL`, and foreign keys with their referenced column and cascade behaviour.
- A `Unique:` line under a table names the extra unique indexes on it. Columns that are part of an *expression* in the index — `datetime(date_time)` on SpatiaLite, `midv_to_instant(date_time)` on PostGIS — cannot be reported by name and are therefore absent from that line. [[Database-constraints]] lists every index in full.
- `id` columns declared `integer PK` are `INTEGER PRIMARY KEY AUTOINCREMENT` on SpatiaLite and `SERIAL` on PostgreSQL/PostGIS.
- Empty descriptions mean the column carries no comment in `create_db.sql`.

Related pages: [[Database]] for the design and the diagrams, [[Database-views]] for the views, [[Database-constraints]] for keys, cascades and triggers.

## Contents

- **[Observation objects](#observation-objects)** — [`obs_points`](#obs_points) · [`obs_lines`](#obs_lines)
- **[Water levels](#water-levels)** — [`w_levels`](#w_levels) · [`w_logger_series`](#w_logger_series) · [`w_levels_logger`](#w_levels_logger)
- **[Water quality](#water-quality)** — [`w_qual_lab`](#w_qual_lab) · [`w_qual_field`](#w_qual_field) · [`w_qual_logger`](#w_qual_logger) · [`s_qual_lab`](#s_qual_lab)
- **[Stratigraphy and construction](#stratigraphy-and-construction)** — [`stratigraphy`](#stratigraphy) · [`screen`](#screen)
- **[Flow and meteorology](#flow-and-meteorology)** — [`w_flow`](#w_flow) · [`meteo`](#meteo)
- **[Geophysics and images](#geophysics-and-images)** — [`seismic_data`](#seismic_data) · [`vlf_data`](#vlf_data) · [`tem_data`](#tem_data) · [`profile_images`](#profile_images)
- **[Metadata and history](#metadata-and-history)** — [`about_db`](#about_db) · [`comments`](#comments) · [`spatial_history`](#spatial_history) · [`zz_interlab4_obsid_assignment`](#zz_interlab4_obsid_assignment)
- **[Data domains](#data-domains)** — [`zz_capacity`](#zz_capacity) · [`zz_capacity_plots`](#zz_capacity_plots) · [`zz_flowtype`](#zz_flowtype) · [`zz_meteoparam`](#zz_meteoparam) · [`zz_screen_plots`](#zz_screen_plots) · [`zz_staff`](#zz_staff) · [`zz_strat`](#zz_strat) · [`zz_stratigraphy_plots`](#zz_stratigraphy_plots)

## Observation objects

### obs_points

The central table of the database. Every point observation object — a well, a borehole, a spring, a gauge, a barometer — is one row here, identified by `obsid`. Nearly every other table refers back to this `obsid`, and most of them cascade on both update and delete (see [[Database-constraints]]).

`east`/`north` and `geometry` are kept in step by four database triggers, so you can edit either the attribute table or the map and the other side follows. `h_toc`, `h_tocags` and `h_gs` are the elevation reference used when the plugin converts a measured distance to a water level in metres above sea level. `capacity` is expected to hold a value from `zz_capacity` but is not constrained by a foreign key.

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | PK, NOT NULL | ID for the observation point |
| name | text |  | Ordinary name for the observation |
| place | text |  | Place for the observation. E.g. estate |
| type | text |  | Type of observation |
| length | double |  | Borehole length from ground surface to bottom (equals to depth if vertical) |
| drillstop | text |  | Drill stop (ex 'Driven to bedrock') |
| diam | double |  | Inner diameter for casing or upper part of borehole |
| material | text |  | Well material |
| screen | text |  | Type of well screen |
| capacity | text |  | Well capacity |
| drilldate | text |  | Date when drilling was completed |
| wmeas_yn | integer |  | 1/0 if water level is to be measured for this point or not |
| wlogg_yn | integer |  | 1/0 if water level if borehole is equipped with a logger or not |
| east | double |  | Eastern coordinate (in the corresponding CRS) |
| north | double |  | Northern coordinate (in the corresponding CRS) |
| ne_accur | double |  | Approximate inaccuracy for coordinates |
| ne_source | text |  | Source for the given position |
| h_toc | double |  | Elevation (masl) for the measuring point |
| h_tocags | double |  | Distance from Measuring point to Ground Surface (m) |
| h_gs | double |  | Ground Surface level (m). |
| h_accur | double |  | Inaccuracy (m) for Measuring Point level |
| h_syst | text |  | Reference system for elevation |
| h_source | text |  | Source for the measuring point elevation (consultancy report or similar) |
| source | text |  | The source for the observation point |
| com_onerow | text |  | Onerow comment |
| com_html | text |  | Multiline formatted comment in html format |
| geometry | point |  |  |

### obs_lines

The second parent table. Line observation objects — seismic profiles, VLF lines, TEM lines, section lines — are one row each, identified by `obsid`. `seismic_data`, `vlf_data`, `tem_data` and `profile_images` hang off it.

The `obsid` values in `obs_lines` and `obs_points` are independent of each other; nothing forces them to be distinct.

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | PK, NOT NULL | ID for observation line |
| name | text |  | Ordinary name for the observation |
| place | text |  | Place for the observation |
| type | text |  | Type of observation |
| source | text |  | The origin for the observation |
| geometry | linestring |  |  |

## Water levels

### w_levels

Manual water level measurements, one row per `obsid` and `date_time`. `meas` is the raw reading — the distance from the measuring point down to the water surface. `level_masl` is the derived elevation, written by **Calculate w level from manual measurements** (see [[Edit-data]]), which subtracts `meas` from the `h_toc` valid at that time.

`h_toc` is stored on the row itself so that a later change to the measuring point elevation does not silently rewrite historical levels.

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | PK, NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_points.obsid |
| date_time | text | PK, NOT NULL | Date and Time for the observation |
| meas | double |  | Distance from measuring point to water level |
| h_toc | double |  | Elevation (masl) for the measuring point at the particular date_time (measuring point elevation may vary by time) |
| level_masl | double |  | Water level elevation (masl) calculated from measuring point and distance from measuring point to water level |
| comment | text |  | Comment |

Unique: `obsid`

### w_logger_series

A logger deployment or one discrete import batch. Introduced in schema 1.10.0 to hold the batch-level metadata that used to be repeated on every reading row, and to make a whole import revertible by deleting a single row.

`source` moved here from `w_levels_logger.source`. It is free text and not a uniqueness key — two series may carry the same `source`. Deleting a series row deletes its readings, because `w_levels_logger.series_id` cascades on delete.

| Column | Type | Constraints | Description |
|---|---|---|---|
| id | integer | PK |  |
| obsid | text | NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_points.obsid |
| source | text |  | Free-text provenance (moved from w_levels_logger.source). Not a uniqueness key - different series may reuse the same source text. |
| instrument | text |  | Optional instrument description or serial |
| description | text |  | Short description, e.g. filename or logger position |
| comment | text |  | Longer free-form notes |

### w_levels_logger

Automatic readings from a level logger, one row per `obsid` and `date_time`. `head_cm` is the raw pressure reading; `level_masl` is filled in by **Edit water level logger data** (see [[Edit-data]]) once the series has been calibrated against manual measurements.

`series_id` links the row to its [`w_logger_series`](#w_logger_series) row and is nullable by design, so rows inserted with plain SQL and no series keep working. `created_at` records when the row entered the database; plugin imports stamp one batch timestamp across the whole import, direct SQL inserts fall back to the column default.

The `source` column of earlier schema versions no longer exists — see [[Upgrading a 1.x database|Upgrading-a-1.x-database]].

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | PK, NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_points.obsid |
| date_time | text | PK, NOT NULL | Date and Time for the observation |
| head_cm | double |  | Pressure (cm water column) on pressure transducer |
| temp_degc | double |  | Temperature degrees C |
| cond_mscm | double |  | Electrical conductivity mS/cm |
| level_masl | double |  | Corresponding Water level elevation (masl) |
| comment | text |  | Comment |
| series_id | integer | FK → w_logger_series.id (ON DELETE CASCADE) | Links to w_logger_series.id. Nullable so direct SQL inserts without a series still work. Plugin imports set it to group rows for revert. |
| created_at | text | NOT NULL | Timestamp for when the row entered the database. Set by Python to a single batch timestamp on plugin imports. Falls back to the column default for direct SQL inserts. |

Unique: `obsid`

## Water quality

### w_qual_lab

Water quality results from laboratory analysis. The primary key is `(report, parameter)`, not `obsid` — one laboratory report covers one sample, and `obsid` plus `date_time` describe where and when that sample was taken.

`reading_num` holds the value when it is a plain number and `reading_txt` holds it when the laboratory reported something like `<0.05`. Import routines fill both where they can.

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_points.obsid |
| depth | double |  | Depth (m below h_gs) from where sample is taken |
| report | text | PK, NOT NULL | Report no from laboratory |
| project | text |  | Project number |
| staff | text |  | Field staff |
| date_time | text |  | Date and Time for the observation |
| anameth | text |  | Analysis method |
| parameter | text | PK, NOT NULL | Measured parameter |
| reading_num | double |  | Value as real number |
| reading_txt | text |  | Value as text (ex. can contain '>' and '<') |
| unit | text |  | Unit |
| comment | text |  | Comment |

### w_qual_field

Water quality measured in the field, one row per `obsid`, `date_time`, `parameter` and `unit`. `depth` is the depth below `h_gs` at which the reading was taken, which matters for profiled measurements in a single well.

A unique index additionally treats a NULL `unit` as the literal `<NULL>`, so two rows that differ only by a missing unit still collide instead of silently duplicating.

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | PK, NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_points.obsid |
| staff | text |  | Field staff |
| date_time | text | PK, NOT NULL | Date and Time for the observation |
| instrument | text |  | Instrument ID |
| parameter | text | PK, NOT NULL | Measured parameter |
| reading_num | double |  | Value as real number |
| reading_txt | text |  | Value as text (ex. can contain '>' and '<') |
| unit | text | PK | Unit |
| depth | double |  | The depth at which the measurement was done |
| comment | text |  | Comment |

Unique: `obsid, parameter`

### w_qual_logger

Water quality readings from a logger — conductivity, temperature and similar parameters recorded automatically. Structurally close to `w_qual_field` but keyed on `instrument` rather than `staff`.

Every database created with 2.0.0 has this table. A database created by Midvatten 1.x gets it through the one-time migration described on [[Upgrading a 1.x database|Upgrading-a-1.x-database]].

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | PK, NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) |  |
| date_time | text | PK, NOT NULL |  |
| instrument | text | PK |  |
| parameter | text | PK, NOT NULL |  |
| reading_num | double |  |  |
| unit | text | PK |  |
| comment | text |  |  |

Unique: `obsid, parameter, instrument`

### s_qual_lab

Laboratory analyses of soil samples, keyed like `w_qual_lab` on `(report, parameter)`. `depth` is the sampling depth in the borehole identified by `obsid`.

The table has no column comments in `create_db.sql`, so the Description column below is empty; the columns mirror `w_qual_lab` one for one apart from the absent `unit` semantics. It became a standard table in schema 1.10.0 and is created in every new database.

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) |  |
| depth | double |  |  |
| report | text | PK, NOT NULL |  |
| project | text |  |  |
| staff | text |  |  |
| date_time | text |  |  |
| anameth | text |  |  |
| parameter | text | PK, NOT NULL |  |
| reading_num | double |  |  |
| reading_txt | text |  |  |
| unit | text |  |  |
| comment | text |  |  |

## Stratigraphy and construction

### stratigraphy

One soil or rock layer from a drilling, keyed on `(obsid, stratid)`. `stratid` numbers the layers from the top down for each `obsid`.

`geoshort` is the short code the plots use: it is looked up in `zz_strat` to find a normalised `strata` value, which is then looked up in `zz_stratigraphy_plots` for colour and hatch. Neither lookup is a foreign key — an unknown `geoshort` renders with the fallback style rather than being rejected. `capacity` is likewise expected to match `zz_capacity` by convention only.

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | PK, NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_points.obsid |
| stratid | integer | PK, NOT NULL | Stratigraphy layer ID for the OBSID |
| depthtop | double |  | Top of the layer in m from ground surface |
| depthbot | double |  | Bottom of the layer in m from ground surface |
| geology | text |  | Full description of geology |
| geoshort | text |  | Short description of geology |
| capacity | text |  | Well development at the layer |
| development | text |  | Well development - Is the flushed water clear and free of suspended solids? |
| comment | text |  | Comment |

### screen

Structured screen and filter intervals per observation point, one row per `(obsid, screenid)`. This is the machine-readable counterpart to the free-text `obs_points.screen` column, and it is what the section plot draws.

`screenshort` is looked up in `zz_screen_plots` for fill, edge colour, hatch and line width; the lookup is a convention, and an unmatched code falls back to the `default` style row. Note that the foreign key on `obsid` here is a plain reference **without** cascade clauses — see [[Database-constraints]].

| Column | Type | Constraints | Description |
|---|---|---|---|
| id | integer | PK |  |
| obsid | text | NOT NULL, FK → obs_points.obsid | Obsid linked to obs_points.obsid |
| screenid | integer | NOT NULL | Screen sequence number per obsid |
| depthtop | double |  | Top of the screen in m from ground surface |
| depthbot | double |  | Bottom of the screen in m from ground surface |
| diam_inner | double |  | Inner diameter of the screen in meters |
| diam_outer | double |  | Outer diameter of the screen in meters |
| screenshort | text |  | Short code used for legend label and style lookup |
| screen | text |  | Full free-text description |
| comment | text |  | Additional notes |

Unique: `obsid, screenid`

## Flow and meteorology

### w_flow

Water flow readings, keyed on `(obsid, instrumentid, flowtype, date_time)`. `flowtype` is one of the values in `zz_flowtype` and is enforced by a real foreign key, so a new flow type must be added to `zz_flowtype` first.

The three seeded flow types each get their own view — `w_flow_momflow`, `w_flow_aveflow`, `w_flow_accvol` (see [[Database-views]]). **Calculate Aveflow from Accvol** (see [[Edit-data]]) derives `Aveflow` rows from consecutive `Accvol` readings.

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | PK, NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_points.obsid |
| instrumentid | text | PK, NOT NULL | Instrument Id |
| flowtype | text | PK, NOT NULL, FK → zz_flowtype.type | Flowtype must correspond to type in flowtypes |
| date_time | text | PK, NOT NULL | Date and Time for the observation |
| reading | double |  | Value (real number) reading for the flow rate |
| unit | text |  | Unit corresponding to the value reading |
| comment | text |  | Comment |

Unique: `obsid, flowtype, instrumentid`

### meteo

Meteorological observations, keyed on `(obsid, instrumentid, parameter, date_time)`. Barometric pressure recorded by a Baro logger lands here, and the logger import uses it to compensate absolute-pressure level readings.

`parameter` is enforced by a foreign key against `zz_meteoparam`. The logger import inserts any missing parameter row into `zz_meteoparam` before importing barometric data, so the constraint does not block an import.

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | PK, NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_points.obsid |
| instrumentid | text | PK, NOT NULL | Instrument ID |
| parameter | text | PK, NOT NULL, FK → zz_meteoparam.parameter | The meteorological parameter |
| date_time | text | PK, NOT NULL | Date and Time for the observation |
| reading_num | double |  | Value (real number) reading for the parameter |
| reading_txt | text |  | Value as text (ex. can contain '>' and '<') |
| unit | text |  | Unit corresponding to the value reading |
| comment | text |  | Comment |

Unique: `obsid, parameter, instrumentid`

## Geophysics and images

### seismic_data

Interpreted results from a seismic survey along an `obs_lines` line, keyed on `(obsid, length)` where `length` is the distance along the line. `ground`, `bedrock` and `gw_table` are interpreted levels, not raw traces, and the section plot draws them as surfaces.

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | PK, NOT NULL, FK → obs_lines.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_lines.obsid |
| length | double | PK, NOT NULL | Length along line |
| ground | double |  | Ground surface level |
| bedrock | double |  | Interpreted level for bedrock surface |
| gw_table | double |  | Interpreted level for limit between unsaturated/saturated conditions |
| comment | text |  | Additional info |

### vlf_data

Raw VLF (very low frequency) measurements along an `obs_lines` line, keyed on `(obsid, length)`. `real_comp` and `imag_comp` are the in-phase and quadrature components as recorded.

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | PK, NOT NULL, FK → obs_lines.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_lines.obsid |
| length | double | PK, NOT NULL | Length along line |
| real_comp | double |  | Raw data real component (in-phase(%)) |
| imag_comp | double |  | Raw data imaginary component |
| comment | text |  | Additional info |

### tem_data

TEM2Go inversion models along an `obs_lines` line. Each row is one inversion result at one position: `thickness` and `resistivity` hold the layer stack as string lists such as `[1.0, 4.0, 5.0]`, so a model of any depth fits in one row.

`doi` is the depth of investigation — the section plot fades or hides the model below it. Several named inversions may coexist for the same line, which is why the unique key includes `inversion_name`.

| Column | Type | Constraints | Description |
|---|---|---|---|
| id | integer | PK |  |
| obsid | text | NOT NULL, FK → obs_lines.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_lines.obsid |
| inversion_name | text | NOT NULL | Name of the model |
| length | double | NOT NULL | Length along line |
| elevation | double |  | Elevation (masl) for top layer |
| data_fit | double |  | Data fit |
| doi | double |  | Depth of investigation (data is unreliable below this depth) |
| thickness | text |  | String list with thickness of layers in meters, ex for inversion with 3 layers: [1.0, 4.0, 5.0] |
| resistivity | text |  | String list with resistivity of the layers, ex for inversion with 3 layers: [29.5, 150.4, 1001.6] |
| comment | text |  | Additional info |

Unique: `obsid, inversion_name, length`

### profile_images

Raster images placed behind a section plot — scanned cross-sections, geophysical results, drawings. `path` points at the file on disk, `extent_left_right_top_bottom` positions it in metres relative to the linked `obs_lines` line, and `clip_left_right_top_bottom` optionally crops away margins in pixels before placing it.

`alias` is the name shown in the section plot and is unique per `obsid`.

| Column | Type | Constraints | Description |
|---|---|---|---|
| id | integer | PK |  |
| obsid | text | NOT NULL, FK → obs_lines.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_lines.obsid |
| alias | text | NOT NULL | The name used in SectionPlot |
| path | text | NOT NULL | Path to image. |
| clip_left_right_top_bottom | text |  | A list of pixels to clip the image with before using it. Ex. [54, 2052, 38, 589] |
| extent_left_right_top_bottom | text | NOT NULL | A list with the image extent in meters relative to the linked obs_lines.obsid line after clip, ex [0.0, 500.0, 40.0, -60.0] |
| source | text |  | Reference for the image (consultancy report or similar) |
| comment | text |  | Additional info |

Unique: `obsid, alias`

## Metadata and history

### about_db

A status log written when the database is created. The first rows record which plugin, QGIS and backend version built the database and which locale was chosen for the data domains; the plugin also stores the `date_time` time zone settings for `w_levels` and `w_levels_logger` here.

It is a log, not a live schema catalogue: it is not maintained as the schema changes, so read the actual table definitions rather than `about_db` when you need the current structure.

| Column | Type | Constraints | Description |
|---|---|---|---|
| id | integer | PK |  |
| tablename | text |  | Name of a table in the db |
| columnname | text |  | Name of column |
| data_type | text |  | Data type of the column |
| not_null | text |  | 1 if NULL-values isn't allowed |
| default_value | text |  | The default value of the column |
| primary_key | text |  | The primary key order number if column is a primary key |
| foreign_key | text |  | Foreign key table(foreign key column) |
| description | text |  | Description for column or table |
| upd_date | text |  | Date for last update |
| upd_sign | text |  | Person responsible for update |

### comments

Free-text notes attached to an observation point at a point in time, keyed on `(obsid, date_time)`. `type` is unconstrained and can be used to separate, for example, field notes from maintenance records.

`staff` is expected to match `zz_staff` by convention; it is not a foreign key.

| Column | Type | Constraints | Description |
|---|---|---|---|
| obsid | text | PK, NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_points.obsid |
| date_time | text | PK, NOT NULL | Date and Time for the comment |
| comment | text | NOT NULL | Comment |
| staff | text | NOT NULL | Staff who made the comment |
| type | text |  | Can be used to distinguish different types of comments |

Unique: `obsid`

### spatial_history

Historical positions and elevations for an observation point. Each row records the values valid from `valid_from_date`, with `valid` marking whether the entry is still the current one.

`obs_points` always holds the current position; this table is where superseded coordinates and measuring-point elevations are kept. Every database created with 2.0.0 has this table; a database created by Midvatten 1.x gets it through the one-time migration described on [[Upgrading a 1.x database|Upgrading-a-1.x-database]].

| Column | Type | Constraints | Description |
|---|---|---|---|
| id | integer | PK |  |
| obsid | text | NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) |  |
| valid_from_date | text | NOT NULL |  |
| east | double |  |  |
| north | double |  |  |
| ne_accur | double |  |  |
| ne_source | text |  |  |
| h_toc | double |  |  |
| h_tocags | double |  |  |
| h_gs | double |  |  |
| h_accur | double |  |  |
| h_syst | text |  |  |
| h_source | text |  |  |
| valid | boolean |  |  |

### zz_interlab4_obsid_assignment

A lookup used by the Interlab4 import to resolve a laboratory's own sampling-point identifiers to a Midvatten `obsid`. Keyed on `(specifik_provplats, provplatsnamn)`, the two attributes the Interlab4 file format carries.

Despite the `zz_` prefix this is not a data domain: it holds project-specific mappings and its `obsid` column is a real foreign key to `obs_points` that cascades on update and delete. It ships empty. See [[Import-data]] for how the import uses it.

| Column | Type | Constraints | Description |
|---|---|---|---|
| specifik_provplats | text | PK, NOT NULL | The attribute Specifik Provplats from interlab4 file format. |
| provplatsnamn | text | PK, NOT NULL | The attribute Provplatsnamn from interlab4 file format. |
| obsid | text | NOT NULL, FK → obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE) | Obsid linked to obs_points.obsid |

## Data domains

The `zz_*` tables hold the controlled vocabularies and the plot styles. Their column definitions are below; the seed values shipped with a new database, which of them are enforced and how to edit them are on [[Data-domains]].

### zz_capacity

Capacity classes and their explanations. Seeded with sixteen values (`''`, `0`, `1`, `2`, then `3`–`6` each with a `-`, plain and `+` variant). `obs_points.capacity` and `stratigraphy.capacity` are expected to hold one of these by convention. Seed values are listed on [[Data-domains]].

| Column | Type | Constraints | Description |
|---|---|---|---|
| capacity | text | PK, NOT NULL | Water capacity (ex. in the range 1-6) |
| explanation | text | NOT NULL | Description of water capacity classes |

### zz_capacity_plots

One plot colour per capacity class. `capacity` is both the primary key and a real foreign key to `zz_capacity`, so a colour cannot be defined for a class that does not exist.

| Column | Type | Constraints | Description |
|---|---|---|---|
| capacity | text | PK, NOT NULL, FK → zz_capacity.capacity | Water capacity (ex. in the range 1-6) |
| color_qt | text | NOT NULL | Hatchcolor codes for Qt plots |

### zz_flowtype

Allowed values for `w_flow.flowtype`, enforced by a foreign key from `w_flow`. Seeded with `Accvol`, `Momflow` and `Aveflow`.

| Column | Type | Constraints | Description |
|---|---|---|---|
| type | text | PK, NOT NULL | Allowed flowtypes |
| explanation | text |  | Explanation of the flowtypes |

### zz_meteoparam

Allowed values for `meteo.parameter`, enforced by a foreign key from `meteo`. Seeded with `precip`, `temp` and `pressure`.

| Column | Type | Constraints | Description |
|---|---|---|---|
| parameter | text | PK, NOT NULL | Allowed meteorological parameters |
| explanation | text |  | Explanation of the parameters |

### zz_screen_plots

Drawing style per `screen.screenshort` for the section plot. Seeded with four styles, including a `default` row used when a `screenshort` has no match.

| Column | Type | Constraints | Description |
|---|---|---|---|
| screenshort | text | PK, NOT NULL |  |
| color_mplot | text |  | matplotlib fill color ('none' for transparent) |
| edgecolor_mplot | text |  | matplotlib border + hatch color (typically 'black') |
| hatch_mplot | text |  | matplotlib hatch pattern (e.g. '///', '|||', 'xx') |
| linewidth_mplot | double |  | matplotlib border line width |

### zz_staff

Field staff initials and names. The plugin offers these as choices in import and edit dialogs. Nothing enforces that `staff` columns elsewhere match a row here, and the table ships empty — fill it with your own project's staff.

| Column | Type | Constraints | Description |
|---|---|---|---|
| staff | text | PK, NOT NULL | Initials of the field staff |
| name | text |  | Name of the field staff |

### zz_strat

Maps the many spellings and abbreviations of a soil type (`geoshort`) onto one normalised class (`strata`). Seeded with both Swedish and English codes for the same classes, so `lera`, `ler`, `le`, `clay` and `cl` all resolve to `clay`.

| Column | Type | Constraints | Description |
|---|---|---|---|
| geoshort | text | PK, NOT NULL | Abbreviation for the strata (stratigraphy class) |
| strata | text | NOT NULL | clay etc |

### zz_stratigraphy_plots

Colour, hatch and brush per normalised `strata` value, used by the stratigraphy and section plots. `strata` is expected to match a `zz_strat.strata` value by convention; there is no foreign key.

| Column | Type | Constraints | Description |
|---|---|---|---|
| strata | text | PK, NOT NULL | clay etc |
| color_mplot | text | NOT NULL | Color codes for matplotlib plots |
| hatch_mplot | text | NOT NULL | Hatch codes for matplotlib plots |
| color_qt | text | NOT NULL | Color codes for Qt plots |
| brush_qt | text | NOT NULL | Brush types for Qt plots |
