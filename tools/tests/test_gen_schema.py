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


def test_parse_column_comments_keeps_columns_named_like_constraints():
    sql = """CREATE TABLE about_db (
primary_key text --The primary key order number
, UNIQUE (a, b)
);
"""
    info = gs.parse_column_comments(sql)
    assert info["about_db"]["primary_key"] == "The primary key order number"
    assert "UNIQUE" not in info["about_db"]


def test_describe_table_reports_on_update_action():
    conn = sqlite3.connect(":memory:")
    conn.executescript("""
        CREATE TABLE obs_points(obsid text PRIMARY KEY);
        CREATE TABLE w_levels(obsid text NOT NULL,
          FOREIGN KEY(obsid) REFERENCES obs_points(obsid) ON UPDATE CASCADE ON DELETE CASCADE);
        CREATE TABLE w_logger_series(id INTEGER PRIMARY KEY);
        CREATE TABLE w_levels_logger(series_id integer,
          FOREIGN KEY(series_id) REFERENCES w_logger_series(id) ON DELETE CASCADE);
    """)
    assert gs.describe_table(conn, "w_levels")[0][2] == (
        "NOT NULL, FK \u2192 obs_points.obsid (ON UPDATE CASCADE, ON DELETE CASCADE)")
    assert gs.describe_table(conn, "w_levels_logger")[0][2] == (
        "FK \u2192 w_logger_series.id (ON DELETE CASCADE)")


def test_unique_indexes_reports_inline_table_constraint_columns():
    conn = sqlite3.connect(":memory:")
    conn.executescript("""
        CREATE TABLE screen(id INTEGER PRIMARY KEY, obsid text, screenid integer,
          UNIQUE (obsid, screenid));
    """)
    assert gs.unique_indexes(conn, "screen") == ["obsid, screenid"]


def test_unique_indexes_falls_back_to_sql_for_expression_index():
    conn = sqlite3.connect(":memory:")
    conn.executescript("""
        CREATE TABLE t(date_time text);
        CREATE UNIQUE INDEX ux ON t(datetime(date_time));
    """)
    assert gs.unique_indexes(conn, "t") == ["datetime(date_time)"]
