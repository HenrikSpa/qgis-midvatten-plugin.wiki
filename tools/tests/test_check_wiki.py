from pathlib import Path
import textwrap
from tools import check_wiki as cw


def make_wiki(tmp_path: Path, files: dict[str, str]) -> Path:
    for name, content in files.items():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(content), encoding="utf-8")
    return tmp_path


def test_find_pages_skips_hidden_dirs(tmp_path):
    root = make_wiki(tmp_path, {
        "Home.md": "ok",
        ".hidden/x.md": "not a page",
        ".superpowers/sdd/task-brief.md": "not a page",
    })
    pages = cw.find_pages(root)
    assert (root / "Home.md") in pages
    assert not any(".hidden" in p.parts for p in pages)
    assert not any(".superpowers" in p.parts for p in pages)


def test_links_reports_missing_page_and_image(tmp_path):
    root = make_wiki(tmp_path, {
        "Home.md": "See [[Import-data]] and [[Nope]] ![x](images/1.9.0/a.png) ![y](images/1.9.0/missing.png)",
        "Import-data.md": "ok",
        "images/1.9.0/a.png": "",
    })
    problems = cw.check_links(root, cw.find_pages(root))
    assert any("Nope" in p for p in problems)
    assert any("missing.png" in p for p in problems)
    assert not any("Import-data" in p for p in problems)


def test_links_accepts_pipe_and_anchor_forms(tmp_path):
    root = make_wiki(tmp_path, {
        "Home.md": "[[Text|Import-data]] [txt](Import-data#general-csv) [[tutorial_data/README]]",
        "Import-data.md": "x", "tutorial_data/README.md": "x",
    })
    assert cw.check_links(root, cw.find_pages(root)) == []


def test_tokens_flags_forbidden_strings_outside_legacy(tmp_path):
    root = make_wiki(tmp_path, {
        "Home.md": "Midvatten v2.0 is here\n> **Figure needed**",
        "Legacy-documentation.md": "v2.0 mention allowed",
        "Release-notes.md": "old v2.0 mention allowed",
    })
    problems = cw.check_tokens(cw.find_pages(root))
    assert len([p for p in problems if "Home.md" in p]) == 2
    assert not any("Legacy" in p or "Release-notes" in p for p in problems)


def test_figures_manifest_roundtrip(tmp_path):
    root = make_wiki(tmp_path, {
        "Plots.md": "![a](images/1.9.0/plots_tsplot.png)",
        "tools/screenshots/manifest.toml": '''
            [plots_tsplot]
            scene = "plots"
            pages = ["Plots"]
            caption = "Time series plot"
            [plots_unused]
            scene = "plots"
            pages = ["Plots"]
            caption = "never referenced"
        ''',
        "images/1.9.0/plots_tsplot.png": "",
    })
    problems = cw.check_figures(root, cw.find_pages(root), root / "tools/screenshots/manifest.toml")
    assert any("plots_unused" in p and "not referenced" in p for p in problems)
    assert not any("plots_tsplot" in p for p in problems)


def test_labels_headings_must_match_actions(tmp_path):
    root = make_wiki(tmp_path, {
        "Import-data.md": "### Import data using general csv format\n### Import stuff wrongly\n",
        "tools/generated/actions.txt": "| Import data to database | Import data using general csv format | import_csv | no | db |\n",
    })
    problems = cw.check_labels([root / "Import-data.md"], root / "tools/generated/actions.txt")
    assert problems == ["Import-data.md: heading 'Import stuff wrongly' is not a menu label"]
