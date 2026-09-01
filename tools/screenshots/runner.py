"""Runs inside QGIS via `qgis --code runner.py --py-args ... --`.

Loads the Midvatten plugin, opens the tutorial database, then executes the
scene modules that produce the requested figures. Never imported on the host.
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
import tomllib
import traceback
from pathlib import Path

import qgis.utils
from qgis.core import QgsApplication, QgsProject
from qgis.PyQt.QtCore import QEventLoop, QTimer, Qt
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
        before = {id(w) for w in QApplication.topLevelWidgets()}
        self.plugin._dispatch(spec)
        self.wait(1500)
        tool = self.plugin._open_tools.get(action_id)
        if tool is not None and isinstance(tool, QWidget):
            return tool
        new = [w for w in QApplication.topLevelWidgets()
               if id(w) not in before and w.isVisible() and w is not self.iface.mainWindow()]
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
    def grab(self, widget: QWidget, figure: str) -> Path:
        self.wait(400)
        widget.raise_()
        QApplication.processEvents()
        path = self.out_dir / f"{figure}.png"
        # widget.grab() only rasterizes the widget's own paint tree, so a
        # popup QMenu or a modal dialog raised over it never shows up (both
        # are separate top-level windows). Grab real on-screen pixels for
        # the widget's rect instead, which composites whatever else is
        # currently drawn on top of it (menus, dialogs, tooltips).
        screen = widget.screen() or QApplication.primaryScreen()
        top_left = widget.mapToGlobal(widget.rect().topLeft())
        pix = screen.grabWindow(0, top_left.x(), top_left.y(), widget.width(), widget.height())
        if not pix.save(str(path)):
            raise RuntimeError(f"could not save {path}")
        self.produced.append(figure)
        return path

    def grab_modal(self, figure: str, delay_ms: int = 800, close: str = "reject") -> None:
        """Schedule a grab of the next modal dialog (for tools that call exec())."""
        def _capture():
            dlg = QApplication.activeModalWidget()
            if dlg is None:
                self.produced.append(f"error:{figure}: no modal dialog appeared")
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
    ap.add_argument("--out", default="/wiki/images/1.9.0")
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
        try:
            module.scene(ctx)
            ctx.wait(1500)  # let grab_modal callbacks fire
        except Exception:
            tb = traceback.format_exc().strip().splitlines()[-1]
            for f in expected:
                results[f] = f"error: {tb}"
            ctx.close_tools()
            continue
        for f in expected:
            results[f] = "ok" if f in ctx.produced else "error: scene finished without producing it"
        for entry in ctx.produced:
            if entry.startswith("error:"):
                _, name, msg = entry.split(":", 2)
                results[name] = f"error:{msg}"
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


QTimer.singleShot(3000, main)
