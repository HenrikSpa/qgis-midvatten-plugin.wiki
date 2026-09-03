# Development guide

This is a guide for developing the Midvatten plugin: repository layout, tests, style, and the wiki's own screenshot/docs pipeline.

## Repository and branches

- `master` is the latest stable branch.
- `ai_test` is the development branch; base new work on it.
- The plugin repository keeps a `_pkgroot/midvatten` relative symlink (→ `..`) and a root `conftest.py` that inserts `_pkgroot/` onto `sys.path`. This lets `import midvatten` resolve from any git worktree without touching the shared QGIS plugins symlink — never repoint `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/midvatten`, since that corrupts imports for other worktrees running concurrently.

## Running tests

```
python3 -m pytest test/
python3 -m pytest test/ -x
python3 -m pytest test/test_export_data.py::TestExportClass::test_method -x
python3 -m pytest test/ -m spatialite
python3 -m pytest test/ -m postgis
```

Use `python3`, not `python`. When diagnosing failures, run tests in this order: `test_create_*_db.py` first (database creation), then `test_db_utils*.py` / `test_midvatten_utils*.py`, then the specific failing test, then the full suite.

Mark each test `@pytest.mark.spatialite` or `@pytest.mark.postgis`.

The unit tests instantiate dialogs against a dummy `iface` and cannot see layout, docking, menus, the message bar or modal flows. For that the plugin repository has its own GUI test harness at `test/gui/run_gui_tests.py`, which drives a real QGIS with the plugin loaded — Qt6 inside the `midvatten-docs:4.2.2` Docker image by default, or `--host` to use the host's own Qt5 QGIS under Xvfb with a throwaway profile. Modes such as `--mode coverage` decide which pass to run:

```
python3 test/gui/run_gui_tests.py --mode coverage           # Qt6 / Docker
python3 test/gui/run_gui_tests.py --mode coverage --host    # Qt5 / host QGIS
```

It is built on the same runner-and-scenes mechanism as this wiki's screenshot pipeline (see [Docs pipeline (this wiki)](#docs-pipeline-this-wiki) below) — the plugin is read-only and the tutorial database is copied to a writable directory before it is opened. The mechanism and its pitfalls are written up in the plugin's `docs/GUI_AUTOMATION.md`.

## Style

- PEP 8 via `ruff check --fix .` and `ruff format .` after any Python change.
- CapWords for classes, snake_case for functions/variables, UPPER_CASE for constants.
- Add type hints to function/method arguments.
- User-facing strings go through `QCoreApplication.translate("context", "text")`.

## SQL safety

Never build SQL with Python string concatenation. Always use:
- `ident(name)` (from `db_utils/dialect.py`) to safely quote table/column identifiers.
- DB-API parameter binding (`?` for SQLite, `%s` for PostgreSQL) for values.
- `execute()`, which accepts both `str` and `psycopg2.sql.Composable`.

## Qt5 and Qt6

The plugin must run on both Qt5 and Qt6 builds of QGIS at the same time — this is a live constraint, not a future goal. Do not add Qt6-only or Qt5-only code paths without a compatibility shim; when removing a Qt5-specific path, check first whether Qt6 loses a capability as a result. In practice this means: no unscoped enum access (qualify enums, for example `Qt.CheckState.Checked` rather than a bare shortname that only exists on one binding), and no `exec_()` — use `exec()`.

## Adding a menu action

Actions are declared as data, not wired by hand. `midvatten_plugin.py::_make_actions()` returns a list of `ActionSpec` entries, built once in `initGui()`. Each spec has:

| Field | Meaning |
|---|---|
| `id` | Unique action id |
| `label` | Menu text, via `QCoreApplication.translate(...)` |
| `icon` | Icon filename under `icons/` |
| `menu` | Submenu: `"import"` \| `"export"` \| `"edit"` \| `"plot"` \| `"report"` \| `"db"` \| `"utils"` |
| `tool_class` | Class to instantiate on click (mutually exclusive with `callback`) |
| `callback` | Plain function to call on click instead of a class |
| `needs_db` | Whether a database connection is required first |
| `critical_layers` | Layer names that must exist/load before the action runs |
| `needs_selection` | Whether the active layer must have a selection |
| `needs_active_layer` | Name of a layer that must be the active layer |
| `persistent` | Whether the dialog/tool stays open across invocations |
| `toolbar` | Whether the action also gets a toolbar button |

To add a new feature: write it as a module under `midvatten/tools/`, then add an `ActionSpec` for it in `_make_actions()` — most new features can copy an existing entry with a similar shape (a modal dialog, a non-modal tool, or a plain callback) and change the id/label/icon/menu.

## Docs pipeline (this wiki)

Screenshots and generated reference tables are built with the tools under `tools/` in this repository, driven from a host CLI, `tools/screenshots/shoot.py`, that runs everything inside a Docker container (QGIS 4.2.2/Qt6 + Xvfb):

```
shoot.py build                       # build the docs image
shoot.py exec [--gui] -- CMD...      # run CMD inside the container (cwd /wiki)
shoot.py shoot --all                 # capture every figure in manifest.toml, one container per scene
shoot.py shoot --figures a,b         # capture specific figures
shoot.py shoot --per-scene           # force one container per scene (also the default for --all)
shoot.py gen-actions                 # regenerate tools/generated/actions.txt from the plugin's action manifest
shoot.py pack                        # zip the tutorial dataset for distribution
```

Every container mounts this repository read-write at `/wiki` and the plugin repository **read-only** at `/plugin` — nothing run inside the container can modify the plugin source. The plugin repository is looked up at `/home/hsai1/dev/midv/midvatten`; if yours is elsewhere, either set `MIDVATTEN_PLUGIN_DIR` or pass `--plugin <path>` to the subcommand.

The Python tests for the tools themselves are:

```
python3 -m pytest tools/tests tools/tutorial_data/tests -q
```

`tools/tests` runs on the host (pure stdlib). `tools/tutorial_data/tests` needs QGIS, so run it inside the container:

```
shoot.py exec -- python3 -m pytest tools/tutorial_data/tests -q
```

Figures are captured by scene modules under `tools/screenshots/scenes/`: each module sets a `FIGURES` list and defines `scene(ctx)`, which uses the `Context` helper from `tools/screenshots/runner.py` (layer lookup, selection, modal-dialog capture, message-bar capture, and so on) to drive the plugin and save PNGs. To add a figure: write or extend a scene module, add a matching entry to `tools/screenshots/manifest.toml` (its `pages` list names the wiki page(s) that must reference it), then reference the figure from that page as a markdown image whose target is the figure's PNG under `images/2.0.0/`.

To rebuild the tutorial dataset:

```
shoot.py exec -- python3 tools/tutorial_data/build.py
shoot.py shoot --figures getting_started_layers_panel --project ""
shoot.py pack
shoot.py exec -- python3 tools/tutorial_data/check_project.py
```

The order matters. `build.py` writes `tutorial.sqlite` and the CSV/logger/lab source files but no QGIS project; `midvatten_tutorial.qgz` is a by-product of the `make_project` scene, which is why the `getting_started_layers_panel` shoot (with `--project ""`, so it starts from an empty project) has to run before `pack` collects the build tree into the zip.

`tools/tutorial_data/build.py` creates `tutorial.sqlite` with the plugin's own `NewDb`, imports the aligned sample CSVs, and writes native import files. `tools/tutorial_data/check_project.py` extracts the packed `.qgz` into a fresh directory outside the build tree and asserts every layer and relation loads — this is the regression check that the packed project is self-contained.

To regenerate the database schema reference:

```
python3 tools/gen_schema.py --db tutorial_data/build/tutorial.sqlite \
  --sql <plugin>/definitions/create_db.sql --out tools/generated/schema.txt
```

Column descriptions come from the `--` comments in `create_db.sql`; table/column structure comes from SQLite PRAGMAs.

## The consistency gate

```
python3 tools/check_wiki.py
```

Pure stdlib, runs on the host, exits 1 on any problem. It checks: internal cross-reference links and markdown links resolve to existing pages; every `#fragment` in a link (same-page or cross-page, wiki-link or markdown) matches a heading on the target page, slugified the way GitHub does it; a short list of forbidden tokens (retired version wording, dead upstream URLs, old function-key references, and a couple of removed menu-label phrasings) is absent, except on pages exempted because they intentionally describe legacy or historical material (page names starting `Legacy`, `Release-notes`, `Tutorial`, `8b.`, `2b.`, `database-historical`); every figure in `manifest.toml` is referenced by *every* page named in its `pages` list and has a matching PNG under the figures directory, no page references a figure absent from the manifest, and each figure reference's alt text is exactly the figure's manifest `caption`; and every third-level heading on a how-to page (Import-data, Export-data, Edit-data, Plots, Reports, Database-management, Utilities) is an exact menu label from `tools/generated/actions.txt`.

Run it before every commit and fix every problem it reports for the page(s) you touched.

## Previewing the wiki before you push

GitHub renders a wiki only from its `master` branch, so there is no draft mode. To see the working tree rendered:

```
python3 tools/preview.py
```

This serves the repository on `http://127.0.0.1:8765` and opens `tools/preview/index.html` in your browser, which renders the pages client-side the way GitHub does: double-bracket wiki links, relative image paths, the sidebar, the footer, heading anchors and Mermaid diagrams. Navigate with the sidebar or by hash (`#Import-data#import-logger-data-diveroffice--levelogger--hobo`); edit a page and reload. It needs internet access for the two rendering libraries. Stop it with Ctrl+C.

## Qt6 test run

```
shoot.py exec -- python3 -m pytest /plugin/test -x
```

This is a known issue, not a working path: it currently fails at collection time under PyQt6, because the test suite creates the QGIS application before `QtWebEngineWidgets` is imported.
