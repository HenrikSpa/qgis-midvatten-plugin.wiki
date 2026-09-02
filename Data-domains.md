The tables whose names begin with `zz_` are the database's controlled vocabularies and its plot styles. They do two different jobs: three of them constrain what may be stored in a data table, and the rest tell the plotting code what colour, hatch or label to use for a value. A new database ships with them filled in, and you are meant to edit them.

The seed values below are those of `definitions/insert_datadomain.sql`, the set used when the database is created with an English locale. Choosing a Swedish locale loads `definitions/insert_datadomain_sv.sql` instead, which has the same structure and the same keys but Swedish explanations and strata names. The locale chosen at creation is recorded in `about_db`.

Column definitions for these tables are on [[Database-tables]]; the foreign keys are listed on [[Database-constraints]].

`zz_interlab4_obsid_assignment` carries the `zz_` prefix but is not a data domain — it maps laboratory sampling-point names onto obsids for the Interlab4 import, holds project data rather than a vocabulary, and ships empty. See [[Database-tables]] and [[Import-data]].

## Enforced or convention?

Only three links from a data table to a `zz_*` table are real foreign keys.

| Column | Domain table | Enforced? |
|---|---|---|
| `w_flow.flowtype` | `zz_flowtype.type` | **yes** — foreign key |
| `meteo.parameter` | `zz_meteoparam.parameter` | **yes** — foreign key |
| `zz_capacity_plots.capacity` | `zz_capacity.capacity` | **yes** — foreign key |
| `stratigraphy.geoshort` | `zz_strat.geoshort` | no — convention |
| `zz_stratigraphy_plots.strata` | `zz_strat.strata` | no — convention |
| `screen.screenshort` | `zz_screen_plots.screenshort` | no — convention |
| `obs_points.capacity`, `stratigraphy.capacity` | `zz_capacity.capacity` | no — convention |
| `w_qual_field.staff`, `w_qual_lab.staff`, `s_qual_lab.staff`, `comments.staff` | `zz_staff.staff` | no — convention |

An enforced value cannot be inserted until the domain row exists: adding a flow type your instrument reports means adding it to `zz_flowtype` first. The plugin does this for you where it can — a barometric logger import inserts any missing `zz_meteoparam` row before it imports the readings — so in practice the constraint rarely blocks an import.

A conventional value is never rejected. An unrecognised `geoshort` or `screenshort` simply falls back to a default drawing style, and an unknown `staff` value is stored as typed. The domain tables here are there to make the plots consistent and to offer you a list to pick from, not to police your data.

## Editing them

**Midvatten ▸ Utilities ▸ Load data domain tables to qgis** loads every `zz_*` table in the database as a QGIS layer in the **Midvatten_data_domains** group. The group is built by listing the tables whose name starts with `zz_`, so a table you add yourself appears too. Edit them as you would any QGIS attribute table: toggle editing, change or add rows, save. See [[Utilities]] for the full description.

Two habits worth keeping. Add rows rather than renaming existing keys — a key is what the data already stored refers to. And when you change a plot style, reopen the plot rather than expecting the map to redraw; the styles are read at plot time.

## zz_flowtype — allowed flow types

Enforced by a foreign key from `w_flow.flowtype`. Each type also has its own view (see [[Database-views]]).

| type | explanation |
|---|---|
| `Accvol` | Accumulated volume |
| `Momflow` | Momentary flow rate |
| `Aveflow` | Average flow since last reading |

## zz_meteoparam — allowed meteorological parameters

Enforced by a foreign key from `meteo.parameter`.

| parameter | explanation |
|---|---|
| `precip` | Precipitation |
| `temp` | Air temperature |
| `pressure` | Barometric pressure |

`pressure` is the one the logger import depends on: barometric compensation of absolute-pressure level readings reads its baro series from `meteo`.

## zz_staff — field staff

**Ships empty.** Fill it with your project's staff. The plugin offers the `staff` values it contains as choices in import and edit dialogs; nothing anywhere enforces that a `staff` column matches a row here.

| Column | Meaning |
|---|---|
| `staff` | initials, the primary key |
| `name` | full name |

## zz_strat — strata synonyms

Maps the many ways a soil type gets written (`geoshort`) onto one normalised class (`strata`). This is the lookup that lets a database contain `lera`, `ler`, `le`, `clay` and `cl` and still draw one colour for clay. `stratigraphy.geoshort` is matched against it by convention, not by a foreign key.

Seeded with 56 rows covering 15 classes, in Swedish and English spellings plus short codes.

| strata | seeded `geoshort` values |
|---|---|
| rock | `berg`, `b`, `rock`, `ro` |
| coarse gravel | `grovgrus`, `grg`, `coarse gravel`, `cgr` |
| gravel | `grus`, `gr`, `gravel` |
| medium gravel | `mellangrus`, `grm`, `medium gravel`, `mgr` |
| fine gravel | `fingrus`, `grf`, `fine gravel`, `fgr` |
| coarse sand | `grovsand`, `sag`, `coarse sand`, `csa` |
| sand | `sand`, `sa` |
| medium sand | `mellansand`, `sam`, `medium sand`, `msa` |
| fine sand | `finsand`, `saf`, `fine sand`, `fsa` |
| silt | `silt`, `si` |
| clay | `lera`, `ler`, `le`, `clay`, `cl` |
| till | `morän`, `moran`, `mn`, `till`, `ti` |
| peat | `torv`, `t`, `peat`, `pt` |
| made ground | `fyll`, `fyllning`, `f`, `made ground`, `mg`, `land fill` |
| unknown | `unknown` |

To make an abbreviation your field team uses render correctly, add a row here mapping it to an existing `strata` — you do not need to touch `zz_stratigraphy_plots`.

## zz_stratigraphy_plots — strata drawing styles

One style per normalised `strata` value, used by the stratigraphy plot and the section plot. `color_mplot`, `hatch_mplot` are matplotlib; `color_qt`, `brush_qt` are the Qt equivalents used by the interactive plots.

| strata | color_mplot | hatch_mplot | color_qt | brush_qt |
|---|---|---|---|---|
| peat | DarkGray | `+` | darkGray | NoBrush |
| made ground | white | `+` | white | DiagCrossPattern |
| clay | yellow | `-` | `#ffeca3` | HorPattern |
| silt | yellow | `\` | yellow | BDiagPattern |
| fine sand | DarkOrange | `.` | orange | Dense5Pattern |
| medium sand | green | `.` | green | Dense4Pattern |
| sand | green | `*` | green | Dense5Pattern |
| coarse sand | green | `*` | green | Dense5Pattern |
| fine gravel | DarkGreen | `o` | darkGreen | Dense6Pattern |
| medium gravel | DarkGreen | `o` | darkGreen | Dense6Pattern |
| gravel | DarkGreen | `O` | darkGreen | Dense7Pattern |
| coarse gravel | DarkGreen | `O` | darkGreen | Dense7Pattern |
| till | cyan | `/` | cyan | CrossPattern |
| rock | red | `x` | red | DiagCrossPattern |
| unknown | white | `x` | white | NoBrush |

Fifteen rows for the fifteen `zz_strat` classes. Note that not every seeded class gets a distinct look — `sand` and `coarse sand` share one, as do `fine gravel` with `medium gravel` and `gravel` with `coarse gravel`. Change a colour here and every plot of that soil type changes with it.

## zz_screen_plots — screen drawing styles

Used by the section plot to draw the intervals in `screen`, matched on `screen.screenshort` by convention. Four styles are seeded.

| screenshort | color_mplot | edgecolor_mplot | hatch_mplot | linewidth_mplot |
|---|---|---|---|---|
| `default` | none | black | *(empty)* | 1.0 |
| `JWS` | none | black | `\|\|\|` | 1.0 |
| `PVC solid` | none | black | *(empty)* | 1.5 |
| `stainless` | none | black | `xx` | 1.0 |

`color_mplot` is `none` throughout, meaning a transparent fill with only the border and hatch drawn. Codes are compared in lower case, so `JWS` and `jws` find the same row. The `default` row is the fallback: a `screenshort` with no matching row — or an empty one — is drawn with it, so an unfamiliar screen type never breaks a plot. If the table cannot be read at all, the plugin warns in the message bar and uses a built-in `default` style so the section plot still renders. Add a row keyed on the short code your project uses to give it its own look.

## zz_capacity — capacity classes

Sixteen classes with a short explanation each. `obs_points.capacity` and `stratigraphy.capacity` are expected to hold one of these `capacity` values, by convention.

| capacity | explanation |
|---|---|
| *(empty string)* | unknown |
| `0` | unknown |
| `1` | above gwl |
| `2` | none |
| `3-`, `3`, `3+` | insignificant |
| `4-`, `4`, `4+` | less good |
| `5-`, `5`, `5+` | good |
| `6-`, `6`, `6+` | very good |

The `-` and `+` variants are separate rows, each with its own colour in `zz_capacity_plots`; the explanation is shared within a numeral.

## zz_capacity_plots — capacity colours

One colour per capacity class, used to tint the stratigraphy plot. `capacity` is both the primary key and a foreign key to `zz_capacity`, so a colour cannot exist for a class that does not — this is the one place among the domain tables where the database checks you.

| capacity | color_qt |
|---|---|
| *(empty string)* | gray |
| `0` | gray |
| `1` | red |
| `2` | magenta |
| `3-` | yellow |
| `3` | yellow |
| `3+` | darkYellow |
| `4-` | green |
| `4` | green |
| `4+` | darkGreen |
| `5-` | cyan |
| `5` | cyan |
| `5+` | darkCyan |
| `6-` | blue |
| `6` | blue |
| `6+` | darkBlue |

The plugin reads capacity, explanation and colour with a single join across `zz_capacity` and `zz_capacity_plots`. If that query fails — a missing table in an old database, for example — it falls back to a hard-coded palette and says so in the message bar, so a plot still appears but your edits to these tables are not reflected in it.

## Adding a domain table of your own

Any table in the database whose name starts with `zz_` is picked up by **Load data domain tables to qgis** and loaded as a layer. That makes the prefix a convenient way to keep a project's own lookup lists — instrument registers, drilling contractors, sample containers — next to the plugin's own, and to edit them the same way. The plugin will not use them for anything, but nothing about them will confuse it either.
