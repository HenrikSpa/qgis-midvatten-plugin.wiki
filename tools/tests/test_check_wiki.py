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
        "Home.md": "See [[Import-data]] and [[Nope]] ![x](images/2.0.0/a.png) ![y](images/2.0.0/missing.png)",
        "Import-data.md": "ok",
        "images/2.0.0/a.png": "",
    })
    problems = cw.check_links(root, cw.find_pages(root))
    assert any("Nope" in p for p in problems)
    assert any("missing.png" in p for p in problems)
    assert not any("Import-data" in p for p in problems)


def test_links_accepts_pipe_and_anchor_forms(tmp_path):
    root = make_wiki(tmp_path, {
        "Home.md": "[[Text|Import-data]] [txt](Import-data#general-csv)",
        "Import-data.md": "x",
    })
    assert cw.check_links(root, cw.find_pages(root)) == []


def test_links_flags_subdirectory_wiki_page(tmp_path):
    # GitHub renders only top-level Markdown as wiki pages, so a [[..]] link into
    # a subdirectory shows empty even though the file exists on disk.
    root = make_wiki(tmp_path, {
        "Home.md": "[[dataset|tutorial_data/README]] ![img](images/2.0.0/a.png)",
        "tutorial_data/README.md": "x", "images/2.0.0/a.png": "",
    })
    problems = cw.check_links(root, cw.find_pages(root))
    assert any("subdirectory" in p and "tutorial_data/README" in p for p in problems)
    # a subdirectory path in an image/file link is still fine
    assert not any("images/2.0.0/a.png" in p for p in problems)


def test_tokens_flags_forbidden_strings_outside_legacy(tmp_path):
    root = make_wiki(tmp_path, {
        "Home.md": "Midvatten 1.9.0 is here\n> **Figure needed**",
        "Legacy-documentation.md": "1.9.0 mention allowed",
        "Release-notes.md": "old 1.9.0 mention allowed",
    })
    problems = cw.check_tokens(cw.find_pages(root))
    assert len([p for p in problems if "Home.md" in p]) == 2
    assert not any("Legacy" in p or "Release-notes" in p for p in problems)


def test_figures_manifest_roundtrip(tmp_path):
    root = make_wiki(tmp_path, {
        "Plots.md": "![Time series plot](images/2.0.0/plots_tsplot.png)",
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
        "images/2.0.0/plots_tsplot.png": "",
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


def test_slugify_follows_github_heading_rules():
    assert cw.slugify("7. Calculate water levels") == "7-calculate-water-levels"
    assert cw.slugify("Add obs_points/obs_lines view") == "add-obs_pointsobs_lines-view"
    assert cw.slugify("Fix 100-row cap (refresh stats)") == "fix-100-row-cap-refresh-stats"


def test_page_anchors_numbers_duplicates_and_skips_code_fences():
    anchors = cw.page_anchors(
        "# Top\n## Notes\n```\n## not a heading\n```\n## Notes\n")
    assert anchors == {"top", "notes", "notes-1"}


def test_anchors_flags_fragment_with_no_matching_heading(tmp_path):
    root = make_wiki(tmp_path, {
        "Home.md": (
            "[ok](Plots#custom-plots) [dead](Plots#create-custom-plot)\n"
            "[[Text|Plots#piper-diagram]] [[Text|Plots#gone]] [self](#local) [nolocal](#missing)\n"
            "## Local\n"
        ),
        "Plots.md": "### Custom plots\n### Piper diagram\n",
    })
    problems = cw.check_anchors(root, cw.find_pages(root))
    assert any("Plots#create-custom-plot" in p for p in problems)
    assert any("Plots#gone" in p for p in problems)
    assert any("#missing" in p for p in problems)
    assert not any("custom-plots" in p or "piper-diagram" in p or "#local'" in p for p in problems)


def test_figures_enforces_every_page_in_the_manifest_pages_list(tmp_path):
    root = make_wiki(tmp_path, {
        "Plots.md": "![Time series plot](images/2.0.0/plots_tsplot.png)",
        "Home.md": "no figures here",
        "tools/screenshots/manifest.toml": '''
            [plots_tsplot]
            scene = "plots"
            pages = ["Plots", "Home"]
            caption = "Time series plot"
        ''',
        "images/2.0.0/plots_tsplot.png": "",
    })
    problems = cw.check_figures(root, cw.find_pages(root), root / "tools/screenshots/manifest.toml")
    assert problems == [
        "manifest figure 'plots_tsplot' lists page 'Home' but that page does not reference it"]


def test_figures_requires_alt_text_to_equal_the_manifest_caption(tmp_path):
    root = make_wiki(tmp_path, {
        "Plots.md": "![Wrong words](images/2.0.0/plots_tsplot.png)",
        "tools/screenshots/manifest.toml": '''
            [plots_tsplot]
            scene = "plots"
            pages = ["Plots"]
            caption = "Time series plot"
        ''',
        "images/2.0.0/plots_tsplot.png": "",
    })
    problems = cw.check_figures(root, cw.find_pages(root), root / "tools/screenshots/manifest.toml")
    assert problems == [
        "Plots.md: figure 'plots_tsplot' alt text 'Wrong words' does not match manifest caption 'Time series plot'"]
