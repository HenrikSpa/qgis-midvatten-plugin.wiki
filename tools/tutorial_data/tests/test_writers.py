from datetime import datetime
from pathlib import Path
import pytest

from tools.tutorial_data import writers as w

ROWS = [(datetime(2011, 3, 1, 12, 0), 224.7, 3.05), (datetime(2011, 3, 1, 13, 0), 224.9, 3.10)]


@pytest.fixture(scope="module")
def parsers():
    pytest.importorskip("qgis.core")
    from midvatten.tools.import_logger import parsers  # noqa: WPS433
    return parsers


def test_diveroffice_mon_roundtrip(tmp_path, parsers):
    p = tmp_path / "OW100.MON"
    w.write_diveroffice_mon(p, "OW100", "V1234", ROWS)
    parsed = parsers.DiverOfficeParser.parse(str(p), "utf-8")
    assert parsed.location == "OW100" and parsed.serial_number == "V1234"
    assert parsed.data["head_cm"].tolist() == [224.7, 224.9]
    assert parsed.data["temp_degc"].tolist() == [3.05, 3.10]


def test_diveroffice_baro_roundtrip(tmp_path, parsers):
    p = tmp_path / "BARO.MON"
    w.write_diveroffice_baro_mon(p, "BARO1", "B9", [(ROWS[0][0], 1013.2, 5.0)])
    parsed = parsers.DiverOfficeBaroParser.parse(str(p), "utf-8")
    assert parsed.data["baro_cmh2o"].tolist() == [1013.2]


def test_levelogger_roundtrip(tmp_path, parsers):
    p = tmp_path / "PW1001.csv"
    w.write_levelogger_csv(p, "PW1001", "2050123", ROWS)
    parsed = parsers.LeveloggerParser.parse(str(p), "utf-8")
    assert parsed.location == "PW1001" and parsed.serial_number == "2050123"
    assert parsed.data["head_cm"].tolist() == [224.7, 224.9]


def test_hobo_roundtrip(tmp_path, parsers):
    p = tmp_path / "PW1002.csv"
    w.write_hobo_csv(p, "PW1002", "10998877", ROWS)
    parsed = parsers.HoboParser.parse(str(p), "utf-8")
    assert parsed.location == "PW1002" and parsed.serial_number == "10998877"
    assert parsed.data["temp_degc"].tolist() == [3.05, 3.10]


def test_interlab4_has_sections_and_utf16(tmp_path):
    p = tmp_path / "lab.lab"
    w.write_interlab4(p,
        samples=[dict(lablittera="L1", provplatsid="Pz0917", provplatsnamn="Pz0917", specifik_provplats="",
                      datum="2009-09-29", tid="12:00", provtagare="DP")],
        results=[dict(lablittera="L1", metod="ISO 17294-2", parameter="Järn", varde="0,06", anm="", enhet="mg/l")])
    text = p.read_text(encoding="utf-16")
    assert text.startswith("#Interlab\n#Version=4.0\n#Tecken=UTF-16\n")
    assert "#Provadm\n" in text and "#Provdat\n" in text and "#Slut" in text
    assert "L1;ISO 17294-2;Järn;;0,06;;mg/l;" in text


def test_fieldlogger_layout(tmp_path):
    p = tmp_path / "field.csv"
    w.write_fieldlogger(p, [dict(sublocation="OW100.level", date_time=datetime(2012, 3, 26, 13, 16),
                                 parametername="level", value="0,62")])
    assert p.read_text(encoding="utf-8").splitlines() == ["Location;Date;Time;Type;Value",
                                                          "OW100.level;2012-03-26;13:16;level;0,62"]


def test_align_csvs_transforms_and_renames(tmp_path):
    src = tmp_path / "src"; src.mkdir()
    (src / "obs_points_4326.csv").write_text("obsid,name,east,north\nOW1,n,15.0,60.0\n")
    (src / "obs_lines_4326.csv").write_text('WKT;obsid\n"LINESTRING (15 60,16 61)";L1\n')
    (src / "w_levels_v110.csv").write_text("obsid,date_time,meas,comment\nOW1,2010-12-08 12:10,0.62,\n")
    out = tmp_path / "out"
    counts = w.align_csvs(src, out, transform=lambda lon, lat: (lon * 10, lat * 10))
    assert counts == {"obs_points.csv": 1, "obs_lines.csv": 1, "w_levels.csv": 1}
    assert (out / "obs_points.csv").read_text().splitlines()[1] == "OW1,n,150.0,600.0"
    assert (out / "obs_lines.csv").read_text().splitlines()[1].startswith('"LINESTRING (150.0 600.0, 160.0 610.0)";L1')


def test_align_csvs_rejects_row_with_wrong_field_count(tmp_path):
    src = tmp_path / "src"; src.mkdir()
    (src / "w_levels_v110.csv").write_text("obsid,date_time,meas,comment\nOW1,2010-12-08 12:10\n")
    out = tmp_path / "out"
    with pytest.raises(ValueError):
        w.align_csvs(src, out, transform=lambda lon, lat: (lon, lat))


def test_hobo_am_and_midnight(tmp_path):
    p = tmp_path / "PW1003.csv"
    rows = [(datetime(2011, 3, 1, 0, 30), None, 3.0), (datetime(2011, 3, 1, 9, 15), None, 3.1)]
    w.write_hobo_csv(p, "PW1003", "10998878", rows)
    text = p.read_text(encoding="utf-8")
    assert '"03/01/11 12:30:00 fm",3.0' in text
    assert '"03/01/11 09:15:00 fm",3.1' in text
