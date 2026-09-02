#!/usr/bin/env python3
"""Host CLI for the wiki screenshot pipeline (Docker + QGIS 4.2.2/Qt6 + Xvfb).

  shoot.py build                       build image midvatten-docs:4.2.2
  shoot.py exec [--gui] -- CMD...      run CMD inside the container (cwd /wiki)
  shoot.py shoot --all | --figures a,b [--dpi 1] [--out images/2.0.0] [--db PATH]
  shoot.py shoot --all --per-scene     one container per scene module (default for --all;
                                        works around a QGIS crash combining certain scenes
                                        in one process -- see manifest.toml's scene column)
  shoot.py gen-actions                 write tools/generated/actions.txt from the plugin manifest
  shoot.py pack                        zip tutorial_data/build into the distributable dataset
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path

WIKI = Path(__file__).resolve().parents[2]
IMAGE = "midvatten-docs:4.2.2"
DEFAULT_PLUGIN = Path(os.environ.get("MIDVATTEN_PLUGIN_DIR", "/home/hsai1/dev/midv/midvatten"))
XVFB = ["xvfb-run", "-a", "-s", "-screen 0 1600x1000x24"]
RUNNER = "/wiki/tools/screenshots/runner.py"
DEFAULT_DB = "/wiki/tutorial_data/build/tutorial.sqlite"
DEFAULT_PROJECT = "/wiki/tutorial_data/build/midvatten_tutorial.qgz"


def container_cmd(args: list[str], gui: bool, plugin_dir: Path = DEFAULT_PLUGIN, env: dict[str, str] | None = None) -> list[str]:
    cmd = ["docker", "run", "--rm", "--init", "--user", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp",
           "-v", f"{WIKI}:/wiki", "-v", f"{plugin_dir}:/plugin:ro", "-w", "/wiki"]
    for key, value in (env or {}).items():
        cmd += ["-e", f"{key}={value}"]
    cmd.append(IMAGE)
    return cmd + (XVFB + args if gui else args)


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd), file=sys.stderr)
    subprocess.run(cmd, check=True)


def cmd_build(_: argparse.Namespace) -> int:
    run(["docker", "build", "-t", IMAGE, str(WIKI / "tools/screenshots")])
    return 0


def cmd_exec(ns: argparse.Namespace) -> int:
    run(container_cmd(ns.cmd, gui=ns.gui, plugin_dir=ns.plugin))
    return 0


def qgis_cmd(py_args: list[str]) -> list[str]:
    return ["qgis", "--nologo", "--profiles-path", "/work", "--profile", "shot",
            "--code", RUNNER, "--py-args", *py_args, "--"]


def _load_manifest() -> dict:
    return tomllib.loads((WIKI / "tools/screenshots/manifest.toml").read_text(encoding="utf-8"))


def _run_one_shoot(ns: argparse.Namespace, figs: list[str]) -> dict[str, str]:
    """Run a single container for the given figure list and return its
    {figure: status} results.

    A crashing container (non-zero exit, e.g. the QGIS segfault described
    on _cmd_shoot_per_scene) does NOT propagate: subprocess.CalledProcessError
    is caught here (deliberately not using the shared run() helper's
    check=True bubbling, which is still exactly right for build/exec/pack/
    gen-actions) and turned into an "error: container exited <rc>" entry for
    every figure this call was asked to produce -- keyed by the real figure
    names, never a shared "runner" key, so results from different scenes in
    an aggregate dict can never collide or silently overwrite each other. A
    missing result file (the container exited 0 but the runner itself never
    wrote .last_run.json) is handled the same way."""
    figures = ",".join(figs)
    py_args = ["--db", ns.db, "--project", ns.project, "--out", f"/wiki/{ns.out}", "--figures", figures]
    result_file = WIKI / "tools/screenshots/.last_run.json"
    result_file.unlink(missing_ok=True)
    try:
        run(container_cmd(qgis_cmd(py_args), gui=True, plugin_dir=ns.plugin, env={"QT_SCALE_FACTOR": str(ns.dpi)}))
    except subprocess.CalledProcessError as e:
        print(f"container exited {e.returncode}", file=sys.stderr)
        return {f: f"error: container exited {e.returncode}" for f in figs}
    if not result_file.exists():
        print("runner produced no result file", file=sys.stderr)
        return {f: "error: no result file" for f in figs}
    return json.loads(result_file.read_text())


def aggregate_results(scenes: dict[str, list[str]], runner_fn) -> dict[str, str]:
    """Run runner_fn(figs) once per scene (in scenes' iteration order),
    merging every scene's {figure: status} dict into one aggregate.

    A crashing/erroring scene's runner_fn call must still return a dict
    covering that scene's own figures (see _run_one_shoot) rather than
    raising, so this loop always continues to the remaining scenes and the
    aggregate always has an entry for every figure across all scenes --
    pulled out of _cmd_shoot_per_scene so it's testable without argparse
    Namespaces or Docker."""
    aggregate: dict[str, str] = {}
    for scene_name, figs in scenes.items():
        print(f"--- scene {scene_name}: {','.join(figs)} ---", file=sys.stderr)
        aggregate.update(runner_fn(figs))
    return aggregate


def _cmd_shoot_per_scene(ns: argparse.Namespace) -> int:
    """One container run per scene module, sequentially, aggregating each
    run's results into one summary printed at the end.

    Exists because some scene modules crash QGIS (a real Qt paint-device
    segfault, not a scene bug) when run back-to-back with certain other
    scenes in the same process -- e.g. edit_loggereditor.py's figures
    followed by plots.py's -- so a single `--all` container run is not
    reliable. Isolating each scene module in its own container sidesteps
    that without needing to know which pairs are unsafe. A scene's own
    container crashing (see _run_one_shoot) must not stop the remaining
    scenes from running, and the summary must still list every figure."""
    manifest = _load_manifest()
    wanted = list(manifest) if ns.all else ns.figures.split(",")
    unknown = [f for f in wanted if f not in manifest]
    if unknown:
        print(f"figures not in manifest: {unknown}", file=sys.stderr)
        return 2
    scenes: dict[str, list[str]] = {}
    for f in wanted:
        scenes.setdefault(manifest[f]["scene"], []).append(f)

    aggregate = aggregate_results(scenes, lambda figs: _run_one_shoot(ns, figs))

    print("\n--- summary ---")
    for name, status in aggregate.items():
        print(f"{name}: {status}")
    failed = {k: v for k, v in aggregate.items() if v != "ok"}
    if failed:
        print(f"\n{len(failed)} figure(s) failed: {sorted(failed)}", file=sys.stderr)
    return 1 if failed else 0


def cmd_shoot(ns: argparse.Namespace) -> int:
    if not ns.all and not ns.figures:
        print("give --all or --figures a,b", file=sys.stderr)
        return 2
    # --all always runs one container per scene (see _cmd_shoot_per_scene's
    # docstring); --per-scene additionally lets an explicit --figures list
    # opt into the same per-scene isolation. A plain --figures list keeps
    # the original single-container behaviour.
    if ns.all or ns.per_scene:
        return _cmd_shoot_per_scene(ns)
    results = _run_one_shoot(ns, ns.figures.split(","))
    failed = {k: v for k, v in results.items() if v != "ok"}
    for name, status in results.items():
        print(f"{name}: {status}")
    return 1 if failed else 0


ZIP_MEMBERS = ["tutorial.sqlite", "midvatten_tutorial.qgz", "csv", "logger", "lab", "fieldlogger", "tem", "images", "dem"]


def cmd_pack(ns: argparse.Namespace) -> int:
    build = WIKI / "tutorial_data/build"
    target = WIKI / "tutorial_data/midvatten_tutorial_data_2.0.0.zip"
    target.unlink(missing_ok=True)
    missing = [m for m in ZIP_MEMBERS if not (build / m).exists()]
    if missing:
        print(f"build incomplete, missing {missing}; run build.py and the make_project scene first", file=sys.stderr)
        return 1
    subprocess.run(["zip", "-rq", str(target), *ZIP_MEMBERS, "-x", "*.aux.xml"], cwd=build, check=True)
    print(target, target.stat().st_size // 1024, "KB")
    return 0


def cmd_gen_actions(ns: argparse.Namespace) -> int:
    out = "/wiki/tools/generated/actions.txt"
    (WIKI / "tools/generated").mkdir(exist_ok=True)
    run(container_cmd(qgis_cmd(["--gen-actions", out]), gui=True, plugin_dir=ns.plugin))
    print((WIKI / "tools/generated/actions.txt").read_text())
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plugin", type=Path, default=DEFAULT_PLUGIN)
    sub = ap.add_subparsers(dest="sub", required=True)
    sub.add_parser("build").set_defaults(fn=cmd_build)
    p = sub.add_parser("exec"); p.add_argument("--gui", action="store_true"); p.add_argument("cmd", nargs=argparse.REMAINDER); p.set_defaults(fn=cmd_exec)
    p = sub.add_parser("shoot")
    p.add_argument("--all", action="store_true"); p.add_argument("--figures", default="")
    p.add_argument("--per-scene", action="store_true",
                    help="one container per scene module instead of one for all requested figures "
                         "(always used for --all; also usable with --figures)")
    p.add_argument("--dpi", type=int, default=1); p.add_argument("--out", default="images/2.0.0")
    p.add_argument("--db", default=DEFAULT_DB); p.add_argument("--project", default=DEFAULT_PROJECT)
    p.set_defaults(fn=cmd_shoot)
    sub.add_parser("gen-actions").set_defaults(fn=cmd_gen_actions)
    sub.add_parser("pack").set_defaults(fn=cmd_pack)
    ns = ap.parse_args(argv)
    if ns.sub == "exec" and ns.cmd and ns.cmd[0] == "--":
        ns.cmd = ns.cmd[1:]
    return ns.fn(ns)


if __name__ == "__main__":
    sys.exit(main())
