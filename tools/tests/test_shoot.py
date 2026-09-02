"""Unit tests for tools/screenshots/shoot.py's per-scene aggregation --
no Docker involved: shoot.run() is monkeypatched to simulate one scene's
container crashing (subprocess.CalledProcessError, as a real QGIS segfault
raises through run()'s check=True) and another scene's container succeeding
normally (writes a real .last_run.json)."""
import json
import subprocess

from tools.screenshots import shoot


def test_run_one_shoot_returns_ok_results(tmp_path, monkeypatch):
    monkeypatch.setattr(shoot, "WIKI", tmp_path)
    (tmp_path / "tools/screenshots").mkdir(parents=True)

    def fake_run(cmd):
        (tmp_path / "tools/screenshots/.last_run.json").write_text(
            json.dumps({"fig_a": "ok", "fig_b": "ok"})
        )

    monkeypatch.setattr(shoot, "run", fake_run)
    ns = _ns()
    results = shoot._run_one_shoot(ns, ["fig_a", "fig_b"])
    assert results == {"fig_a": "ok", "fig_b": "ok"}


def test_run_one_shoot_survives_a_crashing_container(tmp_path, monkeypatch):
    """A container that dies (non-zero exit -- e.g. the QGIS segfault) must
    not raise out of _run_one_shoot: it must return an error entry keyed by
    each requested figure's real name, never a generic shared key."""
    monkeypatch.setattr(shoot, "WIKI", tmp_path)
    (tmp_path / "tools/screenshots").mkdir(parents=True)

    def fake_run(cmd):
        raise subprocess.CalledProcessError(139, cmd)

    monkeypatch.setattr(shoot, "run", fake_run)
    ns = _ns()
    results = shoot._run_one_shoot(ns, ["fig_a", "fig_b"])
    assert results == {
        "fig_a": "error: container exited 139",
        "fig_b": "error: container exited 139",
    }
    assert "runner" not in results


def test_run_one_shoot_survives_a_missing_result_file(tmp_path, monkeypatch):
    """The container exits 0 but never writes .last_run.json -- also must
    not collide across scenes via a shared "runner" key."""
    monkeypatch.setattr(shoot, "WIKI", tmp_path)
    (tmp_path / "tools/screenshots").mkdir(parents=True)

    monkeypatch.setattr(shoot, "run", lambda cmd: None)
    ns = _ns()
    results = shoot._run_one_shoot(ns, ["fig_c"])
    assert results == {"fig_c": "error: no result file"}


def test_aggregate_results_continues_after_a_crashed_scene():
    """A crashed scene's runner_fn must not stop the loop: the aggregate
    must contain error entries for the crashed scene's figures AND ok
    entries for every other scene's figures."""
    scenes = {
        "crashy_scene": ["fig_a", "fig_b"],
        "fine_scene": ["fig_c"],
    }

    def fake_runner(figs):
        if figs == ["fig_a", "fig_b"]:
            return {f: "error: container exited 139" for f in figs}
        return {f: "ok" for f in figs}

    aggregate = shoot.aggregate_results(scenes, fake_runner)
    assert aggregate == {
        "fig_a": "error: container exited 139",
        "fig_b": "error: container exited 139",
        "fig_c": "ok",
    }
    failed = {k: v for k, v in aggregate.items() if v != "ok"}
    assert failed  # exit code 1 in _cmd_shoot_per_scene's own logic
    assert set(aggregate) == {"fig_a", "fig_b", "fig_c"}  # every figure listed


def test_cmd_shoot_per_scene_exit_1_with_full_summary(tmp_path, monkeypatch):
    """End-to-end through _cmd_shoot_per_scene (manifest loaded, containers
    monkeypatched): a crashing scene must not abort the loop before the
    other scene runs, and the process must exit 1 with every figure --
    crashed and ok -- represented in the aggregate/summary."""
    monkeypatch.setattr(shoot, "WIKI", tmp_path)
    (tmp_path / "tools/screenshots").mkdir(parents=True)
    (tmp_path / "tools/screenshots/manifest.toml").write_text(
        '[fig_a]\nscene = "crashy_scene"\n\n'
        '[fig_b]\nscene = "crashy_scene"\n\n'
        '[fig_c]\nscene = "fine_scene"\n'
    )

    calls = []

    def fake_run(cmd):
        calls.append(cmd)
        if len(calls) == 1:
            raise subprocess.CalledProcessError(139, cmd)
        (tmp_path / "tools/screenshots/.last_run.json").write_text(
            json.dumps({"fig_c": "ok"})
        )

    monkeypatch.setattr(shoot, "run", fake_run)
    ns = _ns(all_=True)
    exit_code = shoot._cmd_shoot_per_scene(ns)

    assert exit_code == 1
    assert len(calls) == 2  # the crash didn't stop fine_scene from running


class _NS:
    def __init__(self, all_=False, figures=""):
        self.all = all_
        self.figures = figures
        self.db = "/wiki/tutorial_data/build/tutorial.sqlite"
        self.project = "/wiki/tutorial_data/build/midvatten_tutorial.qgz"
        self.out = "images/1.9.0"
        self.plugin = "/plugin"
        self.dpi = 1
        self.per_scene = False


def _ns(all_=False, figures=""):
    return _NS(all_=all_, figures=figures)
