"""Writers for the native import formats used by the Midvatten tutorial dataset.

Layouts mirror what the plugin parsers accept (tools/import_logger/parsers.py,
tools/import_interlab4.py, tools/import_fieldlogger.py). Pure stdlib.
"""
from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import Callable

LoggerRow = tuple[datetime, float | None, float | None]


def _mon(location: str, serial: str, rows: list[LoggerRow], channels: list[str]) -> str:
    lines = ["[Logger settings]", f"  Serial number           =..00-{serial}  214.", f"  Location                ={location}",
             f"  Number of channels      ={len(channels)}"]
    for i, name in enumerate(channels, 1):
        lines += [f"[Channel {i}]", f"  Identification          ={name}"]
    lines += ["[Data]", str(len(rows))]
    for dt, head, temp in rows:
        fields = "".join(f"{'' if v is None else f'{v:.3f}':>12}" for v in (head, temp)[: len(channels)])
        lines.append(f"{dt:%Y/%m/%d %H:%M:%S}.0{fields}")
    lines.append("END OF DATA FILE OF DATALOGGER FOR WINDOWS")
    return "\n".join(lines) + "\n"


def write_diveroffice_mon(path: Path, location: str, serial: str, rows: list[LoggerRow], channel: str = "WATER HEAD (WC)") -> None:
    Path(path).write_text(_mon(location, serial, rows, [channel, "TEMPERATURE"]), encoding="utf-8")


def write_diveroffice_baro_mon(path: Path, location: str, serial: str, rows: list[LoggerRow]) -> None:
    Path(path).write_text(_mon(location, serial, rows, ["PRESSURE", "TEMPERATURE"]), encoding="utf-8")


def write_levelogger_csv(path: Path, location: str, serial: str, rows: list[LoggerRow]) -> None:
    lines = [f"Serial_number: {serial}", f"Location: {location}", "LEVEL", "UNIT: cm", "TEMPERATURE",
             "Date;Time;ms;LEVEL;TEMPERATURE"]
    lines += [f"{dt:%Y-%m-%d};{dt:%H:%M:%S};0;{'' if h is None else h};{'' if t is None else t}" for dt, h, t in rows]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_hobo_csv(path: Path, label: str, serial: str, rows: list[LoggerRow], tz: str = "GMT+01:00") -> None:
    lines = ['"Plot Title: tutorial"',
             f'"#","Date Time, {tz}","Temp, °C (LGR S/N: {serial}, SEN S/N: {serial}, LBL: {label})"']
    for i, (dt, _head, temp) in enumerate(rows, 1):
        hour = dt.hour % 12 or 12
        ampm = "fm" if dt.hour < 12 else "em"
        lines.append(f'{i},"{dt:%m/%d/%y} {hour:02d}:{dt:%M:%S} {ampm}",{temp}')
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


_PROVADM = ("Lablittera;Namn;Adress;Postnr;Ort;Kommunkod;Projekt;Laboratorium;Provtyp;Provtagare;Registertyp;"
            "ProvplatsID;Provplatsnamn;Specifik provplats;Provtagningsorsak;Provtyp;Provtypspecifikation;Bedömning;"
            "Kemisk bedömning;Mikrobiologisk bedömning;Kommentar;År;Provtagningsdatum;Provtagningstid;Inlämningsdatum;Inlämningstid;")
_PROVDAT = ("Lablittera;Metodbeteckning;Parameter;Mätvärdetext;Mätvärdetal;Mätvärdetalanm;Enhet;Rapporteringsgräns;"
            "Detektionsgräns;Mätosäkerhet;Mätvärdespår;Parameterbedömning;Kommentar;")


def write_interlab4(path: Path, samples: list[dict], results: list[dict]) -> None:
    lines = ["#Interlab", "#Version=4.0", "#Tecken=UTF-16", "#Textavgränsare=Nej", "#Decimaltecken=,", "#Provadm", _PROVADM]
    for s in samples:
        lines.append(";".join([s["lablittera"], "Midvatten AB", "", "", "", "", "Tutorial", "Demo-Laboratoriet", "GV",
                               s.get("provtagare", ""), "", s["provplatsid"], s["provplatsnamn"], s.get("specifik_provplats", ""),
                               "Kontroll", "Grundvatten", "", "", "", "", "", s["datum"][:4], s["datum"], s["tid"], s["datum"], s["tid"]]) + ";")
    lines += ["#Provdat", _PROVDAT]
    for r in results:
        lines.append(";".join([r["lablittera"], r["metod"], r["parameter"], "", r["varde"], r.get("anm", ""), r["enhet"],
                               "", "", "", "", "", ""]) + ";")
    lines.append("#Slut")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-16")


def write_fieldlogger(path: Path, observations: list[dict]) -> None:
    lines = ["Location;Date;Time;Type;Value"]
    for o in observations:
        dt = o["date_time"]
        lines.append(f"{o['sublocation']};{dt:%Y-%m-%d};{dt:%H:%M};{o['parametername']};{o['value']}")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


RENAMES = {"obs_points_4326.csv": "obs_points.csv", "obs_lines_4326.csv": "obs_lines.csv",
           "w_levels_v110.csv": "w_levels.csv", "w_flow_v110.csv": "w_flow.csv", "w_qual_field_v110.csv": "w_qual_field.csv",
           "w_qual_lab_v110.csv": "w_qual_lab.csv", "seismic_data_v102.csv": "seismic_data.csv", "vlf_data_v102.csv": "vlf_data.csv",
           "stratigraphy.csv": "stratigraphy.csv", "meteo.csv": "meteo.csv"}


def _transform_wkt(wkt: str, transform: Callable[[float, float], tuple[float, float]]) -> str:
    kind, coords = wkt.split("(", 1)
    pairs = [c.split() for c in coords.rstrip(")").split(",")]
    moved = [transform(float(x), float(y)) for x, y in pairs]
    return f"{kind.strip()} ({', '.join(f'{e} {n}' for e, n in moved)})"


def _quote_field(value: str, delimiter: str, force: bool) -> str:
    needs_quoting = force or delimiter in value or '"' in value or "\n" in value
    if not needs_quoting:
        return value
    return '"' + value.replace('"', '""') + '"'


def align_csvs(src_dir: Path, out_dir: Path, transform: Callable[[float, float], tuple[float, float]]) -> dict[str, int]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}
    for src_name, dst_name in RENAMES.items():
        src = Path(src_dir) / src_name
        if not src.exists():
            continue
        text = src.read_text(encoding="utf-8").splitlines()
        delimiter = ";" if text[0].count(";") > text[0].count(",") else ","
        reader = list(csv.reader(text, delimiter=delimiter))
        header, body = reader[0], [r for r in reader[1:] if r]
        for n, row in enumerate(body, start=2):
            if len(row) != len(header):
                raise ValueError(f"{src_name}: row {n} has {len(row)} fields, header has {len(header)}")
        quote_cols: set[int] = set()
        if dst_name == "obs_points.csv":
            ei, ni = header.index("east"), header.index("north")
            for row in body:
                east, north = transform(float(row[ei]), float(row[ni]))
                row[ei], row[ni] = str(east), str(north)
        if dst_name == "obs_lines.csv":
            wi = header.index("WKT")
            header[wi] = "geometry"
            quote_cols = {wi}
            for row in body:
                row[wi] = _transform_wkt(row[wi], transform)
        lines = [delimiter.join(_quote_field(cell, delimiter, i in quote_cols) for i, cell in enumerate(header))]
        for row in body:
            lines.append(delimiter.join(_quote_field(cell, delimiter, i in quote_cols) for i, cell in enumerate(row)))
        (out_dir / dst_name).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="")
        counts[dst_name] = len(body)
    return counts
