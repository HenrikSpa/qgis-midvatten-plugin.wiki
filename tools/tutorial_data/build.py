#!/usr/bin/env python3
"""Build the Midvatten tutorial dataset (runs inside the docs container).

  python3 tools/tutorial_data/build.py --src tutorial_data/source --out tutorial_data/build

Creates tutorial.sqlite with plugin 1.9.0's own NewDb, imports the aligned
CSVs through MidvDataImporter, calculates w_levels.h_toc/level_masl the way
the plugin's Calculate w level tool does, adds logger series, screens, TEM, a
profile image and a DEM, and writes the native import files with writers.py.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from qgis.core import QgsApplication, QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsPointXY, QgsProject  # noqa: E402

sys.path.insert(0, "/plugin/_pkgroot")
sys.path.insert(0, "/wiki")
from tools.tutorial_data import writers  # noqa: E402

EPSG = 3006
LOGGER_SERIES = [  # obsid, source file, instrument, description
    ("OW100", "logger/OW100_diveroffice.MON", "Diver DI501 V1234", "Diver in dug well OW100"),
    ("PW1001", "logger/PW1001_levelogger.csv", "Levelogger 2050123", "Levelogger in production well PW1001"),
]
SCREEN_CODES = ["JWS", "PVC solid", "stainless", "default"]


def transform_factory():
    tr = QgsCoordinateTransform(QgsCoordinateReferenceSystem("EPSG:4326"), QgsCoordinateReferenceSystem(f"EPSG:{EPSG}"), QgsProject.instance())
    def transform(lon: float, lat: float) -> tuple[float, float]:
        p = tr.transform(QgsPointXY(lon, lat))
        return round(p.x(), 2), round(p.y(), 2)
    return transform


def read_csv(path: Path) -> list[list[str]]:
    import csv
    text = path.read_text(encoding="utf-8").splitlines()
    delimiter = ";" if text[0].count(";") > text[0].count(",") else ","
    return [r for r in csv.reader(text, delimiter=delimiter) if r]


def create_db(dbpath: Path) -> str:
    from midvatten.tools.create_db import NewDb
    from midvatten.test.mocks_for_tests import DummyInterface2
    iface = DummyInterface2().mock
    with mock.patch("qgis.utils.iface", iface):
        db = NewDb()
        db.create_new_spatialite_db(db._read_version(), user_select_crs="n", epsg_code=str(EPSG), delete_srids=True,
                                    w_levels_logger_timezone="", w_levels_timezone="", locale="en_US", dbpath=str(dbpath))
    return json.dumps({"spatialite": {"dbpath": str(dbpath)}})


def import_table(db_settings: str, table: str, rows: list[list[str]], **kwargs) -> int:
    from midvatten.tools.import_data_to_db import MidvDataImporter
    from midvatten.tools.utils.db_utils import DbConnectionManager
    from midvatten.test.mocks_for_tests import DummyInterface2
    with mock.patch("qgis.utils.iface", DummyInterface2().mock), \
         mock.patch("midvatten.tools.utils.dialog_utils.Askuser") as ask:
        ask.return_value.result = 1
        conn = DbConnectionManager(db_settings)
        n = MidvDataImporter().general_import(dest_table=table, file_data=rows, skip_confirmation=True,
                                              _dbconnection=conn, **kwargs)
        conn.commit_and_closedb()
    return n


def split_logger(src: Path) -> dict[str, list[writers.LoggerRow]]:
    """One 2016 series becomes three: OW100 (as is), PW1001 (offset), PW1002 (temperature only)."""
    rows = read_csv(src)[1:]

    def _parse_dt(s: str) -> datetime:
        fmt = "%Y-%m-%d %H:%M:%S" if s.count(":") == 2 else "%Y-%m-%d %H:%M"
        return datetime.strptime(s, fmt)

    parsed = [(_parse_dt(r[0]), float(r[1]), float(r[2])) for r in rows]
    return {
        "OW100": parsed,
        "PW1001": [(dt, round(h - 35.0, 3), round(t + 0.4, 3)) for dt, h, t in parsed[::2]],
        "PW1002": [(dt, None, round(t + 1.1, 3)) for dt, h, t in parsed[::6]],
        "BARO": [(dt, round(1010.0 + 8.0 * ((i % 48) / 48.0), 2), t) for i, (dt, h, t) in enumerate(parsed[::3])],
    }


def add_logger_series(dbpath: Path, series: dict[str, list[writers.LoggerRow]]) -> None:
    conn = sqlite3.connect(dbpath)
    conn.enable_load_extension(True)
    conn.load_extension("mod_spatialite")
    for obsid, source, instrument, description in LOGGER_SERIES:
        cur = conn.execute("INSERT INTO w_logger_series (obsid, source, instrument, description) VALUES (?,?,?,?)",
                           (obsid, Path(source).name, instrument, description))
        sid = cur.lastrowid
        conn.executemany("INSERT INTO w_levels_logger (obsid, date_time, head_cm, temp_degc, series_id) VALUES (?,?,?,?,?)",
                         [(obsid, f"{dt:%Y-%m-%d %H:%M:%S}", h, t, sid) for dt, h, t in series[obsid]])
    conn.commit()
    conn.close()


def calculate_w_levels(dbpath: Path) -> dict:
    """Fill w_levels.h_toc and level_masl, exactly as the plugin's "Calculate
    w level from manual measurements" tool does (tools/calculate_level.py).

    That tool runs two statements: first it copies obs_points.h_toc into every
    w_levels row that has a measurement, then it computes
    level_masl = h_toc - meas for the rows that got an h_toc. No rounding, and
    h_toc is written whether or not it already had a value (its "Overwrite
    previous calculations" checkbox, on by default, only controls whether rows
    that already have a level_masl are recomputed -- here nothing has one yet).
    Doing it at build time means the shipped tutorial database has the manual
    water levels a reader needs for the logger editor's calibration figures.
    """
    conn = sqlite3.connect(dbpath)
    try:
        with conn:
            h_toc = conn.execute(
                "UPDATE w_levels SET h_toc = (SELECT obs_points.h_toc FROM obs_points"
                " WHERE w_levels.obsid = obs_points.obsid) WHERE meas IS NOT NULL"
            ).rowcount
            level_masl = conn.execute(
                "UPDATE w_levels SET level_masl = h_toc - meas"
                " WHERE h_toc IS NOT NULL AND meas IS NOT NULL"
            ).rowcount
    finally:
        conn.close()
    return {"h_toc": h_toc, "level_masl": level_masl}


SEISMIC_LINES = {  # obsid, WNW-ESE polyline vertices (east, north), m; deterministic, sited among obs_points/obs_lines
    "S1": [(535950.0, 6711560.0), (536150.0, 6711520.0), (536330.0, 6711540.0)],
    "S2": [(535700.0, 6711200.0), (535900.0, 6711230.0), (536080.0, 6711190.0), (536200.0, 6711140.0)],
    "S3": [(535500.0, 6710850.0), (535790.0, 6710880.0), (536050.0, 6710820.0)],
}


def add_seismic_lines(dbpath: Path) -> int:
    """Insert obs_lines rows for the seismic profiles S1-S3.

    The vendored 2016 obs_lines_4326.csv only carries the two VLF lines
    (vlf01, vlf02); seismic_data.csv references S1/S2/S3, which have no
    obs_lines row and thus no FK target, so general_import silently drops
    every seismic_data row (0 imported). We add synthetic lines here (not
    editing source CSVs) so seismic_data has a home. The vertices run
    through the obs_points cluster (east ~535215-538180, north
    ~6710743-6711749) rather than off-site, so section plots and overview
    maps show them among the wells.
    """
    conn = sqlite3.connect(dbpath)
    conn.enable_load_extension(True)
    conn.load_extension("mod_spatialite")
    rows = []
    for obsid, vertices in SEISMIC_LINES.items():
        wkt = "LINESTRING(" + ", ".join(f"{e} {n}" for e, n in vertices) + ")"
        rows.append((obsid, f"Seismic line {obsid}", "site A", "seismic", "Tutorial synthetic geometry", wkt))
    conn.executemany(
        f"INSERT INTO obs_lines (obsid, name, place, type, source, geometry) "
        f"VALUES (?,?,?,?,?, GeomFromText(?, {EPSG}))",
        rows,
    )
    conn.commit(); conn.close()
    return len(rows)


def add_screens(dbpath: Path, out: Path) -> int:
    conn = sqlite3.connect(dbpath)
    wells = conn.execute("SELECT obsid, length FROM obs_points WHERE length > 3 ORDER BY obsid").fetchall()
    rows = []
    for i, (obsid, length) in enumerate(wells):
        rows.append((obsid, 1, round(length - 2.0, 2), round(length, 2), 0.05, 0.06, SCREEN_CODES[i % 4], f"{SCREEN_CODES[i % 4]} screen"))
    conn.executemany("INSERT INTO screen (obsid, screenid, depthtop, depthbot, diam_inner, diam_outer, screenshort, screen) VALUES (?,?,?,?,?,?,?,?)", rows)
    conn.commit(); conn.close()
    # Also write the same rows as csv/screen.csv so the tutorial can import
    # screen data through the general CSV import, not just via this script.
    header = ["obsid", "screenid", "depthtop", "depthbot", "diam_inner", "diam_outer", "screenshort", "screen"]
    (out / "csv").mkdir(parents=True, exist_ok=True)
    with (out / "csv/screen.csv").open("w", encoding="utf-8", newline="") as fh:
        fh.write(",".join(header) + "\n")
        for r in rows:
            fh.write(",".join(str(x) for x in r) + "\n")
    return len(rows)


def site_elevation(dbpath: Path) -> float:
    """Mean ground level of the tutorial site, used as the vertical datum for
    every synthetic dataset (DEM, TEM soundings, profile image).

    The synthetic data used to be generated around 40-45 m a.s.l. while the
    imported obs_points stand at 308-327 m, so a section plot spanned 350 m of
    y-axis with the boreholes squashed into a few pixels. OW100 is excluded: it
    comes from a different (2016) source at 41.7 m and is not part of this site.
    """
    conn = sqlite3.connect(dbpath)
    try:
        avg = conn.execute("SELECT avg(h_gs) FROM obs_points WHERE h_gs > 100").fetchone()[0]
    finally:
        conn.close()
    return float(round(avg))


def add_tem_and_image(dbpath: Path, out: Path) -> None:
    from midvatten.test.synthetic_tem_data import synthetic_soundings
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    site_z = site_elevation(dbpath)
    rows = synthetic_soundings("vlf02", "tutorial_inversion", n_positions=12, spacing_m=100.0, surface_masl=site_z)
    conn = sqlite3.connect(dbpath)
    conn.executemany("INSERT INTO tem_data (obsid, inversion_name, length, elevation, data_fit, doi, thickness, resistivity) VALUES (?,?,?,?,?,?,?,?)",
                     [(r["obsid"], r["inversion_name"], r["length"], r["elevation"], r["data_fit"], r["doi"], r["thickness"], r["resistivity"]) for r in rows])
    (out / "tem").mkdir(exist_ok=True)
    with (out / "tem/tem_vlf02.csv").open("w") as fh:
        fh.write("obsid;inversion_name;length;elevation;data_fit;doi;thickness;resistivity\n")
        for r in rows:
            fh.write(";".join(str(r[k]) for k in ("obsid", "inversion_name", "length", "elevation", "data_fit", "doi", "thickness", "resistivity")) + "\n")
    (out / "images").mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 3))
    # matplotlib extent is (left, right, bottom, top); the image covers the
    # 108 m below the ground surface, ending 3 m above it.
    ax.imshow([[((x * 7 + y * 13) % 50) for x in range(80)] for y in range(30)], cmap="viridis", aspect="auto",
              extent=[0, 1200, site_z - 105, site_z + 3])
    ax.set_xlabel("m along vlf02"); ax.set_ylabel("m a.s.l."); fig.tight_layout()
    fig.savefig(out / "images/profile_vlf02.png", dpi=100); plt.close(fig)
    conn.execute("INSERT INTO profile_images (obsid, alias, path, extent_left_right_top_bottom, source) VALUES (?,?,?,?,?)",
                 ("vlf02", "resistivity", "images/profile_vlf02.png",
                  f"[0.0, 1200.0, {site_z + 3}, {site_z - 105}]", "Tutorial synthetic image"))
    conn.commit(); conn.close()


def add_dem(dbpath: Path, out: Path) -> None:
    from osgeo import gdal, osr
    import numpy as np
    conn = sqlite3.connect(dbpath)
    conn.enable_load_extension(True)
    conn.load_extension("mod_spatialite")
    (px0, py0, px1, py1) = conn.execute("SELECT MIN(east), MIN(north), MAX(east), MAX(north) FROM obs_points").fetchone()
    (lx0, ly0, lx1, ly1) = conn.execute(
        "SELECT MIN(MbrMinX(geometry)), MIN(MbrMinY(geometry)), MAX(MbrMaxX(geometry)), MAX(MbrMaxY(geometry)) FROM obs_lines"
    ).fetchone()
    conn.close()
    xmin = min(px0, lx0) - 500
    ymin = min(py0, ly0) - 500
    xmax = max(px1, lx1) + 500
    ymax = max(py1, ly1) + 500
    nx, ny = 200, 200
    xs = np.linspace(xmin, xmax, nx); ys = np.linspace(ymax, ymin, ny)
    grid = site_elevation(dbpath) + 6.0 * np.sin((xs[None, :] - xmin) / 400.0) + 4.0 * np.cos((ys[:, None] - ymin) / 300.0)
    (out / "dem").mkdir(exist_ok=True)
    ds = gdal.GetDriverByName("GTiff").Create(str(out / "dem/dem_3006.tif"), nx, ny, 1, gdal.GDT_Float32)
    ds.SetGeoTransform((xmin, (xmax - xmin) / nx, 0, ymax, 0, -(ymax - ymin) / ny))
    srs = osr.SpatialReference(); srs.ImportFromEPSG(EPSG); ds.SetProjection(srs.ExportToWkt())
    ds.GetRasterBand(1).WriteArray(grid.astype("float32")); ds.FlushCache(); ds = None


def write_native_files(out: Path, series: dict[str, list[writers.LoggerRow]], csv_rows: dict[str, list[list[str]]]) -> None:
    (out / "logger").mkdir(exist_ok=True)
    writers.write_diveroffice_mon(out / "logger/OW100_diveroffice.MON", "OW100", "V1234", series["OW100"])
    writers.write_diveroffice_baro_mon(out / "logger/BARO1_diveroffice_baro.MON", "BARO1", "B0007", series["BARO"])
    writers.write_levelogger_csv(out / "logger/PW1001_levelogger.csv", "PW1001", "2050123", series["PW1001"])
    writers.write_hobo_csv(out / "logger/PW1002_hobo.csv", "PW1002", "10998877", series["PW1002"])
    lab = csv_rows["w_qual_lab.csv"]
    hdr = lab[0]; body = lab[1:]
    obs_i, rep_i, dt_i, met_i, par_i, num_i, unit_i, staff_i = (hdr.index(k) for k in ("obsid", "report", "date_time", "anameth", "parameter", "reading_num", "unit", "staff"))
    chosen = {r[rep_i] for r in body if r[obs_i] in ("Pz0917", "Pz0918", "Pz1005")}
    chosen = sorted(chosen)[:4]
    samples, results = [], []
    for rep in chosen:
        rows = [r for r in body if r[rep_i] == rep]
        obsid = rows[0][obs_i]
        provplats = "Unknown site 7" if rep == chosen[-1] else obsid   # one unmatched site demonstrates "Assign obsids"
        samples.append(dict(lablittera=rep, provplatsid=provplats, provplatsnamn=provplats, specifik_provplats="",
                            datum=rows[0][dt_i][:10], tid=rows[0][dt_i][11:16] or "12:00", provtagare=rows[0][staff_i]))
        results += [dict(lablittera=rep, metod=r[met_i], parameter=r[par_i], varde=r[num_i].replace(".", ","), anm="", enhet=r[unit_i]) for r in rows]
    (out / "lab").mkdir(exist_ok=True)
    writers.write_interlab4(out / "lab/interlab4_tutorial.lab", samples, results)
    (out / "fieldlogger").mkdir(exist_ok=True)
    obs = [dict(sublocation="OW100.level", date_time=datetime(2013, 5, 2, 9, 30), parametername="level", value="0,71"),
           dict(sublocation="PW1001.level", date_time=datetime(2013, 5, 2, 10, 5), parametername="level", value="3,12"),
           dict(sublocation="PW1001.wqual", date_time=datetime(2013, 5, 2, 10, 10), parametername="temp", value="6,4"),
           dict(sublocation="PW1001.wqual", date_time=datetime(2013, 5, 2, 10, 10), parametername="cond", value="41,0")]
    writers.write_fieldlogger(out / "fieldlogger/fieldlogger_tutorial.csv", obs)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--src", type=Path, default=Path("tutorial_data/source"))
    ap.add_argument("--out", type=Path, default=Path("tutorial_data/build"))
    ns = ap.parse_args(argv)
    app = QgsApplication([], False); app.initQgis()
    out = ns.out.resolve()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    counts = writers.align_csvs(ns.src, out / "csv", transform_factory())
    dbpath = out / "tutorial.sqlite"
    settings = create_db(dbpath)
    csv_rows = {name: read_csv(out / "csv" / name) for name in counts}
    order = ["obs_points.csv", "obs_lines.csv", "stratigraphy.csv", "w_levels.csv", "w_flow.csv", "w_qual_field.csv",
             "w_qual_lab.csv", "meteo.csv", "seismic_data.csv", "vlf_data.csv"]
    imported = {}
    for name in order:
        table = name[:-4]
        kwargs = {"source_srid": EPSG} if table == "obs_lines" else {}
        imported[table] = import_table(settings, table, csv_rows[name], **kwargs)
        if table == "obs_lines":
            imported["seismic_lines"] = add_seismic_lines(dbpath)
    calculated = calculate_w_levels(dbpath)
    series = split_logger(ns.src / "w_levels_logger.csv")
    add_logger_series(dbpath, series)
    imported["screen"] = add_screens(dbpath, out)
    add_tem_and_image(dbpath, out)
    add_dem(dbpath, out)
    write_native_files(out, series, csv_rows)
    print(json.dumps({"aligned": counts, "imported": imported, "calculated": calculated}, indent=2))
    app.exitQgis()
    return 0


if __name__ == "__main__":
    sys.exit(main())
