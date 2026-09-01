import sqlite3
from tools import gen_schema as gs

SQL = """CREATE TABLE screen /*Structured screen intervals*/(
SPATIALITE id INTEGER PRIMARY KEY AUTOINCREMENT
POSTGIS id SERIAL PRIMARY KEY
, obsid text NOT NULL --Obsid linked to obs_points.obsid
, depthtop double --Top of the screen in m from ground surface
, UNIQUE (obsid, screenid)
);
"""


def test_parse_column_comments_extracts_table_and_column_descriptions():
    info = gs.parse_column_comments(SQL)
    assert info["screen"]["__table__"] == "Structured screen intervals"
    assert info["screen"]["obsid"] == "Obsid linked to obs_points.obsid"
    assert info["screen"]["depthtop"] == "Top of the screen in m from ground surface"


def test_describe_table_reports_pk_and_fk(tmp_path):
    conn = sqlite3.connect(":memory:")
    conn.executescript("""
        CREATE TABLE obs_points(obsid text PRIMARY KEY);
        CREATE TABLE w_levels(obsid text NOT NULL, date_time text NOT NULL, meas double,
          PRIMARY KEY(obsid, date_time), FOREIGN KEY(obsid) REFERENCES obs_points(obsid) ON DELETE CASCADE);
    """)
    rows = gs.describe_table(conn, "w_levels")
    assert rows[0] == ("obsid", "text", "PK, NOT NULL, FK → obs_points.obsid (ON DELETE CASCADE)")
    assert rows[2] == ("meas", "double", "")
