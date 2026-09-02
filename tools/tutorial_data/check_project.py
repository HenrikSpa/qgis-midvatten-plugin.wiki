#!/usr/bin/env python3
"""Verify the packed tutorial .qgz is self-contained (runs inside the docs container).

Extracts the committed zip into a fresh temp directory outside
/wiki/tutorial_data/build (so relative/id-based layer references are the only
thing that can make it work), opens the project, and asserts every layer is
valid and every relation is valid. This is the regression check for the
Screens (screen <-> obs_points) relation surviving a zip extracted to an
arbitrary location, per Task 9 review Finding 1.

  python3 tools/screenshots/shoot.py exec -- python3 tools/tutorial_data/check_project.py
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from qgis.core import QgsApplication, QgsProject  # noqa: E402

WIKI = Path("/wiki")
ZIP_PATH = WIKI / "tutorial_data/midvatten_tutorial_data_1.9.0.zip"


def main() -> int:
    if not ZIP_PATH.exists():
        print(f"missing {ZIP_PATH}; run shoot.py pack first", file=sys.stderr)
        return 1

    extract_dir = Path(tempfile.mkdtemp(prefix="midvatten_check_"))
    assert "/wiki/tutorial_data/build" not in str(extract_dir)
    with zipfile.ZipFile(ZIP_PATH) as zf:
        zf.extractall(extract_dir)

    project_path = extract_dir / "midvatten_tutorial.qgz"
    if not project_path.exists():
        print(f"midvatten_tutorial.qgz not found in extracted zip at {extract_dir}", file=sys.stderr)
        shutil.rmtree(extract_dir, ignore_errors=True)
        return 1

    qgs = QgsApplication([], False)
    qgs.initQgis()
    try:
        project = QgsProject.instance()
        ok_read = project.read(str(project_path))
        if not ok_read:
            print(f"QgsProject.read() failed for {project_path}", file=sys.stderr)
            return 1

        layers = list(project.mapLayers().values())
        print(f"layers ({len(layers)}):")
        invalid_layers = []
        for layer in layers:
            valid = layer.isValid()
            print(f"  {'OK ' if valid else 'BAD'} {layer.name()}")
            if not valid:
                invalid_layers.append(layer.name())

        relations = project.relationManager().relations()
        print(f"relations ({len(relations)}):")
        invalid_relations = []
        for rel in relations.values():
            valid = rel.isValid()
            print(f"  {'OK ' if valid else 'BAD'} {rel.name()} ({rel.referencingLayer().name() if rel.referencingLayer() else '?'} -> {rel.referencedLayer().name() if rel.referencedLayer() else '?'})")
            if not valid:
                invalid_relations.append(rel.name())

        failures = []
        if invalid_layers:
            failures.append(f"invalid layers: {invalid_layers}")
        if not relations:
            failures.append("no relations found in project")
        if invalid_relations:
            failures.append(f"invalid relations: {invalid_relations}")

        if failures:
            print("FAIL: " + "; ".join(failures), file=sys.stderr)
            return 1

        print(f"OK: {len(layers)} valid layers, {len(relations)} valid relations (extracted to {extract_dir})")
        return 0
    finally:
        qgs.exitQgis()
        shutil.rmtree(extract_dir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
