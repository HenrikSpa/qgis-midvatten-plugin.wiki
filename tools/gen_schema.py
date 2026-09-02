#!/usr/bin/env python3
"""Generate tools/generated/schema.txt from tutorial.sqlite and definitions/create_db.sql.

Usage: python3 tools/gen_schema.py --db tutorial_data/build/tutorial.sqlite \
         --sql /home/hsai1/dev/midv/midvatten/definitions/create_db.sql --out tools/generated/schema.txt
Column descriptions come from the `--` comments in create_db.sql; structure from PRAGMAs.
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

TABLE_RE = re.compile(r"CREATE TABLE (\w+)\s*(?:/\*(.*?)\*/)?\s*\(", re.S)
CONSTRAINT_CLAUSE_RE = re.compile(r"(UNIQUE|FOREIGN\s+KEY|PRIMARY\s+KEY|CHECK)\s*\(", re.I)


def parse_column_comments(sql_text: str) -> dict[str, dict[str, str]]:
    info: dict[str, dict[str, str]] = {}
    current = None
    for line in sql_text.splitlines():
        m = TABLE_RE.search(line)
        if m:
            current = m.group(1)
            info[current] = {"__table__": (m.group(2) or "").strip()}
            continue
        if current is None:
            continue
        if line.strip().startswith(")"):
            current = None
            continue
        stripped = line.strip()
        if stripped.startswith(("SPATIALITE", "POSTGIS", ",")) or re.match(r"^\w+ ", stripped):
            body = re.sub(r"^(SPATIALITE|POSTGIS)\s+", "", stripped).lstrip(", ")
            if CONSTRAINT_CLAUSE_RE.match(body):
                continue
            name = body.split()[0]
            comment = body.split("--", 1)[1].strip() if "--" in body else ""
            if comment:
                info[current][name] = comment
    return info


def describe_table(conn: sqlite3.Connection, name: str) -> list[tuple[str, str, str]]:
    fks = {}
    for (_id, _seq, table, frm, to, on_update, on_delete, _m) in conn.execute(f"PRAGMA foreign_key_list('{name}')"):
        actions = [f"ON {kind} {action}" for kind, action in (("UPDATE", on_update), ("DELETE", on_delete))
                   if action and action != "NO ACTION"]
        extra = f" ({', '.join(actions)})" if actions else ""
        fks[frm] = f"FK → {table}.{to}{extra}"
    rows = []
    for (_cid, col, ctype, notnull, _default, pk) in conn.execute(f"PRAGMA table_info('{name}')"):
        ctype = ctype.lower()
        flags = []
        if pk:
            flags.append("PK")
        if notnull:
            flags.append("NOT NULL")
        if col in fks:
            flags.append(fks[col])
        rows.append((col, ctype, ", ".join(flags)))
    return rows


def unique_indexes(conn: sqlite3.Connection, name: str) -> list[str]:
    out = []
    for (_seq, idx, unique, origin, _p) in conn.execute(f"PRAGMA index_list('{name}')"):
        if unique and origin != "pk":
            names = [col for (_seqno, _cid, col) in conn.execute(f"PRAGMA index_info('{idx}')") if col is not None]
            if names:
                out.append(", ".join(names))
                continue
            sql = conn.execute("SELECT sql FROM sqlite_master WHERE name=?", (idx,)).fetchone()[0] or ""
            cols = sql[sql.find("(") + 1: sql.rfind(")")] if "(" in sql else idx
            out.append(cols)
    return out


def render(conn: sqlite3.Connection, comments: dict[str, dict[str, str]]) -> str:
    lines = []
    tables = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' "
        "AND name NOT LIKE 'geometry_columns%' AND name NOT LIKE 'spatial_ref_sys%' AND name NOT LIKE 'idx_%' "
        "AND name NOT IN ('SpatialIndex','ElementaryGeometries','KNN','KNN2','geom_cols_ref_sys','sql_statements_log',"
        "'spatialite_history','views_geometry_columns','virts_geometry_columns','data_licenses','layer_styles') "
        "AND name NOT LIKE '%_auth' AND name NOT LIKE '%_statistics' AND name NOT LIKE '%_field_infos' "
        "AND name NOT LIKE 'vector_%' AND name NOT LIKE 'raster_%' AND name NOT LIKE 'topology%' AND name NOT LIKE 'networks%' "
        "AND name NOT LIKE 'stored_%' AND name NOT LIKE 'iso_metadata%' AND name NOT LIKE 'wms_%' AND name NOT GLOB 'SE_*' AND name NOT LIKE 'rl2map_%' "
        "ORDER BY name")]
    for t in tables:
        desc = comments.get(t, {})
        lines += [f"## {t}", "", desc.get("__table__", ""), "", "| Column | Type | Constraints | Description |", "|---|---|---|---|"]
        for col, ctype, flags in describe_table(conn, t):
            lines.append(f"| {col} | {ctype} | {flags} | {desc.get(col, '')} |")
        for cols in unique_indexes(conn, t):
            lines.append(f"\nUnique: `{cols}`")
        lines.append("")
    lines += ["## Views", ""]
    for (name,) in conn.execute("SELECT name FROM sqlite_master WHERE type='view' ORDER BY name"):
        lines.append(f"- `{name}`")
    lines += ["", "## Triggers", ""]
    for (name, tbl) in conn.execute("SELECT name, tbl_name FROM sqlite_master WHERE type='trigger' ORDER BY name"):
        lines.append(f"- `{name}` on `{tbl}`")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", required=True, type=Path)
    ap.add_argument("--sql", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ns = ap.parse_args(argv)
    conn = sqlite3.connect(f"file:{ns.db}?mode=ro", uri=True)
    ns.out.parent.mkdir(parents=True, exist_ok=True)
    ns.out.write_text(render(conn, parse_column_comments(ns.sql.read_text(encoding="utf-8"))), encoding="utf-8")
    print(f"wrote {ns.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
