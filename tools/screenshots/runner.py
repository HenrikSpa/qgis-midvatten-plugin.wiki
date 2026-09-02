"""Runs inside QGIS via `qgis --code runner.py --py-args ... --`.

Loads the Midvatten plugin, opens the tutorial database, then executes the
scene modules that produce the requested figures. Never imported on the host.
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
import tomllib
import traceback
from pathlib import Path

import qgis.utils
from qgis.core import QgsApplication, QgsProject
from qgis.PyQt import sip
from qgis.PyQt.QtCore import QEventLoop, QTimer
from qgis.PyQt.QtWidgets import QApplication, QDialog, QWidget

HERE = Path("/wiki/tools/screenshots")
RESULT_FILE = HERE / ".last_run.json"


class Context:
    def __init__(self, plugin, iface, out_dir: Path):
        self.plugin = plugin
        self.iface = iface
        self.out_dir = out_dir
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.produced: list[str] = []
        self.errors: dict[str, str] = {}

    # --- time ---------------------------------------------------------
    def wait(self, ms: int) -> None:
        loop = QEventLoop()
        QTimer.singleShot(ms, loop.quit)
        loop.exec()

    # --- layers -------------------------------------------------------
    def layer(self, name: str):
        layers = QgsProject.instance().mapLayersByName(name)
        if not layers:
            raise LookupError(f"layer {name!r} not loaded; load default layers first")
        return layers[0]

    def select(self, layer_name: str, expression: str) -> int:
        lyr = self.layer(layer_name)
        lyr.selectByExpression(expression)
        return lyr.selectedFeatureCount()

    def activate(self, layer_name: str):
        lyr = self.layer(layer_name)
        self.iface.setActiveLayer(lyr)
        return lyr

    # --- plugin actions -------------------------------------------------
    def open_action(self, action_id: str) -> QWidget:
        spec = next(s for s in self.plugin._actions_manifest if s.id == action_id)
        # id() keys a fresh, short-lived PyQt wrapper object returned by
        # topLevelWidgets() on each call -- once that wrapper is garbage
        # collected its address is routinely reused for the *next* call's
        # wrappers, so a plain `id(w) not in before` set-membership check is
        # unreliable and can spuriously report a genuinely new, visible
        # top-level widget as "not new" (observed with non-persistent tools
        # such as LoggerImport/Interlab4Import/FieldloggerImport). Key on
        # the underlying C++ object's address via sip.unwrapinstance
        # instead, which is stable across wrapper re-creation.
        before = {sip.unwrapinstance(w) for w in QApplication.topLevelWidgets()}
        self.plugin._dispatch(spec)
        self.wait(1500)
        tool = self.plugin._open_tools.get(action_id)
        if tool is not None and isinstance(tool, QWidget):
            return tool
        new = [w for w in QApplication.topLevelWidgets()
               if sip.unwrapinstance(w) not in before and w.isVisible()
               and w is not self.iface.mainWindow()]
        if not new:
            raise RuntimeError(f"action {action_id} opened no visible window")
        return max(new, key=lambda w: w.width() * w.height())

    def close_tools(self) -> None:
        for w in list(QApplication.topLevelWidgets()):
            if w is self.iface.mainWindow() or not w.isVisible():
                continue
            if isinstance(w, QDialog):
                w.reject()
            else:
                w.close()
        self.wait(300)

    # --- capture --------------------------------------------------------
    def grab(self, widget: QWidget, figure: str, compose: bool = False) -> Path:
        """Save a screenshot of `widget` to `<out_dir>/<figure>.png`.

        Default (compose=False): rasterize the widget's own paint tree via
        widget.grab(). Correct for dialogs, docks, tab pages and other child
        widgets, and immune to whatever else happens to be on screen.

        compose=True: grab real on-screen pixels for the widget's rect
        instead, compositing whatever else is currently drawn over it. Use
        this only when the figure needs something that is not part of the
        widget's own paint tree but is drawn on top of it as a separate
        top-level window -- e.g. a popped-up QMenu (Qt::Popup) layered over
        the main window, as in the home_midvatten_menu figure. In this mode
        the capture rect is clamped to the screen geometry, and if the
        widget extends off-screen the figure is reported as an error rather
        than silently saving a cropped/wrong image.
        """
        self.wait(400)
        widget.raise_()
        QApplication.processEvents()
        path = self.out_dir / f"{figure}.png"
        if compose:
            screen = widget.screen() or QApplication.primaryScreen()
            top_left = widget.mapToGlobal(widget.rect().topLeft())
            rect = (top_left.x(), top_left.y(), widget.width(), widget.height())
            screen_geom = screen.geometry()
            fits = (rect[0] >= screen_geom.x() and rect[1] >= screen_geom.y()
                    and rect[0] + rect[2] <= screen_geom.x() + screen_geom.width()
                    and rect[1] + rect[3] <= screen_geom.y() + screen_geom.height())
            if not fits:
                raise RuntimeError(f"{figure}: widget extends off-screen ({rect} vs {screen_geom})")
            pix = screen.grabWindow(0, *rect)
        else:
            pix = widget.grab()
        if not pix.save(str(path)):
            raise RuntimeError(f"could not save {path}")
        self.produced.append(figure)
        return path

    def grab_modal(self, figure: str, delay_ms: int = 800, close: str = "reject") -> None:
        """Schedule a grab of the next modal dialog (for tools that call exec())."""
        def _capture():
            dlg = QApplication.activeModalWidget()
            if dlg is None:
                self.errors[figure] = "no modal dialog appeared"
                return
            self.grab(dlg, figure)
            getattr(dlg, close)()
        QTimer.singleShot(delay_ms, _capture)

    def find_child(self, widget: QWidget, object_name: str) -> QWidget:
        child = widget.findChild(QWidget, object_name)
        if child is None:
            names = sorted({c.objectName() for c in widget.findChildren(QWidget) if c.objectName()})
            raise LookupError(f"no child {object_name!r}; available: {names}")
        return child

    def main_window(self):
        return self.iface.mainWindow()


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="")
    ap.add_argument("--project", default="")
    ap.add_argument("--out", default="/wiki/images/2.0.0")
    ap.add_argument("--figures", default="")
    ap.add_argument("--gen-actions", default="")
    argv = [a for a in sys.argv[1:] if a != "--"]
    return ap.parse_args(argv)


def start_plugin():
    qgis.utils.loadPlugin("midvatten")
    qgis.utils.startPlugin("midvatten")
    return qgis.utils.plugins["midvatten"]


def open_database(plugin, dbpath: str) -> None:
    settings = json.dumps({"spatialite": {"dbpath": dbpath}})
    QgsProject.instance().writeEntry("Midvatten", "database", settings)
    plugin.ms.load_settings()


def write_actions(plugin, path: str) -> None:
    submenus = {"import": "Import data to database", "export": "Export data from database",
                "edit": "Edit data in database", "plot": "Plots", "report": "Reports",
                "db": "Database management", "utils": "Utilities"}
    lines = ["| Submenu | Label | id | Toolbar | Requires |", "|---|---|---|---|---|"]
    for s in plugin._actions_manifest:
        req = []
        if s.needs_db:
            req.append("db")
        if s.critical_layers:
            req.append("layers: " + ", ".join(s.critical_layers))
        if s.needs_selection:
            req.append("selection")
        if s.needs_active_layer:
            req.append(f"active layer: {s.needs_active_layer}")
        lines.append(f"| {submenus[s.menu]} | {s.label} | {s.id} | {'yes' if s.toolbar else 'no'} | {'; '.join(req)} |")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_scenes(ctx: Context, figures: list[str]) -> dict[str, str]:
    manifest = tomllib.loads((HERE / "manifest.toml").read_text(encoding="utf-8"))
    wanted = list(manifest) if figures == ["ALL"] else figures
    unknown = [f for f in wanted if f not in manifest]
    if unknown:
        raise SystemExit(f"figures not in manifest: {unknown}")
    results: dict[str, str] = {}
    sys.path.insert(0, str(HERE))
    for module_name in dict.fromkeys(manifest[f]["scene"] for f in wanted):
        module = importlib.import_module(f"scenes.{module_name}")
        expected = [f for f in module.FIGURES if f in wanted]
        produced_before = len(ctx.produced)
        try:
            module.scene(ctx)
            ctx.wait(1500)  # let grab_modal callbacks fire
        except Exception:
            tb = traceback.format_exc().strip().splitlines()[-1]
            produced_now = set(ctx.produced[produced_before:])
            for f in expected:
                if f in produced_now:
                    results[f] = "ok"
                elif f in ctx.errors:
                    results[f] = f"error: {ctx.errors[f]}"
                else:
                    results[f] = f"error: {tb}"
            ctx.close_tools()
            continue
        produced_now = set(ctx.produced[produced_before:])
        for f in expected:
            if f in ctx.errors:
                results[f] = f"error: {ctx.errors[f]}"
            elif f in produced_now:
                results[f] = "ok"
            else:
                results[f] = "error: scene finished without producing it"
        ctx.close_tools()
    return results


def main() -> None:
    ns = parse_args()
    results: dict[str, str] = {}
    try:
        plugin = start_plugin()
        if ns.gen_actions:
            write_actions(plugin, ns.gen_actions)
            results["gen-actions"] = "ok"
        else:
            if ns.db:
                open_database(plugin, ns.db)
            if ns.project and Path(ns.project).exists():
                QgsProject.instance().read(ns.project)
                open_database(plugin, ns.db)  # project read resets the entry
            mw = qgis.utils.iface.mainWindow()
            mw.resize(1600, 1000)
            mw.showMaximized()
            ctx = Context(plugin, qgis.utils.iface, Path(ns.out))
            ctx.wait(2000)
            results = run_scenes(ctx, ns.figures.split(",") if ns.figures else [])
    except Exception:
        results["runner"] = "error: " + traceback.format_exc().strip().splitlines()[-1]
        traceback.print_exc()
    RESULT_FILE.write_text(json.dumps(results, indent=2))
    QTimer.singleShot(500, QgsApplication.instance().quit)
    QTimer.singleShot(5000, lambda: os._exit(0))


QTimer.singleShot(3000, main)
