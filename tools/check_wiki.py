#!/usr/bin/env python3
"""Wiki consistency gate: links, anchors, forbidden tokens, figure manifest, feature labels.

Usage: python3 tools/check_wiki.py [--root DIR] [--labels tools/generated/actions.txt]
       [--manifest tools/screenshots/manifest.toml]
Exit code 1 if any problem is found. Pure stdlib; runs on the host.
"""
from __future__ import annotations

import argparse
import re
import sys
import tomllib
from pathlib import Path

HOWTO_PAGES = {"Import-data", "Export-data", "Edit-data", "Plots", "Reports",
               "Database-management", "Utilities"}
EXEMPT_PREFIXES = ("Legacy", "Release-notes", "Tutorial", "8b.", "2b.", "database-historical")
FORBIDDEN = [r"\b1\.9\.0\b", r"Figure needed", r"jkall/qgis-midvatten-plugin/wiki",
             r"\bF7\b", r"\bF8\b", r"\bF9\b", r"\bF1[012]\b", r"Upgrade database", r"Calculate statistics"]
WIKILINK = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
MDLINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
FIGURE = re.compile(r"!\[([^\]]*)\]\(images/2\.0\.0/([^)]+)\.png\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*$")
FENCE = re.compile(r"^\s*(```|~~~)")


def slugify(heading: str) -> str:
    """GitHub's heading anchor: lowercase, spaces to '-', drop other punctuation."""
    slug = heading.strip().lower().replace(" ", "-")
    return "".join(c for c in slug if c.isalnum() or c in "-_")


def page_anchors(text: str) -> set[str]:
    """Every anchor GitHub generates for this page's headings, duplicates numbered."""
    anchors: set[str] = set()
    seen: dict[str, int] = {}
    in_fence = False
    for line in text.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if not m:
            continue
        slug = slugify(m.group(2))
        if not slug:
            continue
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        anchors.add(slug if count == 0 else f"{slug}-{count}")
    return anchors


def find_pages(root: Path) -> list[Path]:
    return sorted(
        p for p in root.rglob("*.md")
        if not any(part.startswith(".") for part in p.relative_to(root).parts)
    )


def _is_exempt(page: Path) -> bool:
    return page.name.startswith(EXEMPT_PREFIXES)


def _page_exists(root: Path, target: str) -> bool:
    name = target.split("#", 1)[0].strip()
    if not name or name.startswith(("http://", "https://", "mailto:")):
        return True
    return (root / f"{name}.md").exists() or (root / name).exists()


def _resolve(root: Path, name: str) -> Path | None:
    for candidate in (root / f"{name}.md", root / name):
        if candidate.is_file():
            return candidate
    return None


def check_anchors(root: Path, pages: list[Path]) -> list[str]:
    """Every '#fragment' in a link must match a slugified heading on the target page."""
    anchors: dict[Path, set[str]] = {}

    def anchors_for(page: Path) -> set[str]:
        if page not in anchors:
            anchors[page] = page_anchors(page.read_text(encoding="utf-8"))
        return anchors[page]

    problems = []
    for page in pages:
        text = page.read_text(encoding="utf-8")
        rel = page.relative_to(root)
        targets = [m.group(2) or m.group(1) for m in WIKILINK.finditer(text)]
        targets += [m.group(1) for m in MDLINK.finditer(text)]
        for target in targets:
            if "#" not in target or target.startswith(("http://", "https://", "mailto:")):
                continue
            name, fragment = target.split("#", 1)
            name, fragment = name.strip(), fragment.strip()
            if not fragment:
                continue
            target_page = page if not name else _resolve(root, name)
            if target_page is None:
                continue  # missing page is reported by check_links
            if fragment not in anchors_for(target_page):
                problems.append(f"{rel}: link '{target}' has no matching heading on the target page")
    return problems


def check_links(root: Path, pages: list[Path]) -> list[str]:
    problems = []
    for page in pages:
        text = page.read_text(encoding="utf-8")
        rel = page.relative_to(root)
        for m in WIKILINK.finditer(text):
            target = m.group(2) or m.group(1)
            if not _page_exists(root, target):
                problems.append(f"{rel}: wiki link to missing page '{target}'")
                continue
            name = target.split("#", 1)[0].strip()
            if name and not name.startswith(("http://", "https://", "mailto:")) and "/" in name:
                problems.append(
                    f"{rel}: wiki link '{target}' points into a subdirectory; "
                    f"GitHub renders only top-level pages, so it shows empty")
        for m in MDLINK.finditer(text):
            target = m.group(1)
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if not _page_exists(root, target):
                problems.append(f"{rel}: link/image to missing target '{target}'")
    return problems


def check_tokens(pages: list[Path]) -> list[str]:
    problems = []
    for page in pages:
        if _is_exempt(page):
            continue
        for lineno, line in enumerate(page.read_text(encoding="utf-8").splitlines(), 1):
            for pattern in FORBIDDEN:
                if re.search(pattern, line):
                    problems.append(f"{page.name}:{lineno}: forbidden token /{pattern}/")
    return problems


def check_figures(root: Path, pages: list[Path], manifest_path: Path) -> list[str]:
    manifest = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
    referenced: dict[str, set[str]] = {}
    captions: list[tuple[str, str, str]] = []
    for page in pages:
        for m in FIGURE.finditer(page.read_text(encoding="utf-8")):
            referenced.setdefault(m.group(2), set()).add(page.stem)
            captions.append((page.stem, m.group(2), m.group(1)))
    problems = []
    for name, entry in manifest.items():
        if name not in referenced:
            problems.append(f"manifest figure '{name}' is not referenced by any page")
            continue
        if not (root / "images/2.0.0" / f"{name}.png").exists():
            problems.append(f"manifest figure '{name}' has no PNG under images/2.0.0/")
        for expected_page in entry.get("pages", []):
            if expected_page not in referenced[name]:
                problems.append(
                    f"manifest figure '{name}' lists page '{expected_page}' but that page does not reference it")
    for name, pages_using in referenced.items():
        if name not in manifest:
            problems.append(f"figure '{name}' used by {sorted(pages_using)} is missing from manifest")
    for page_stem, name, alt in captions:
        caption = manifest.get(name, {}).get("caption")
        if caption is not None and alt != caption:
            problems.append(
                f"{page_stem}.md: figure '{name}' alt text {alt!r} does not match manifest caption {caption!r}")
    return problems


def load_labels(actions_txt: Path) -> set[str]:
    labels = set()
    for line in actions_txt.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0] not in ("Submenu", "---") and not cells[0].startswith("-"):
            labels.add(cells[1])
    return labels


def check_labels(pages: list[Path], actions_txt: Path) -> list[str]:
    labels = load_labels(actions_txt) | {"Midvatten Settings", "About", "Reset settings", "Load default db-layers to qgis"}
    problems = []
    for page in pages:
        if page.stem not in HOWTO_PAGES:
            continue
        for line in page.read_text(encoding="utf-8").splitlines():
            if line.startswith("### "):
                heading = line[4:].strip()
                if heading not in labels:
                    problems.append(f"{page.name}: heading '{heading}' is not a menu label")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", type=Path)
    ap.add_argument("--labels", default="tools/generated/actions.txt", type=Path)
    ap.add_argument("--manifest", default="tools/screenshots/manifest.toml", type=Path)
    args = ap.parse_args(argv)
    root = args.root.resolve()
    pages = find_pages(root)
    problems = check_links(root, pages) + check_anchors(root, pages) + check_tokens(pages)
    if (root / args.manifest).exists():
        problems += check_figures(root, pages, root / args.manifest)
    if (root / args.labels).exists():
        problems += check_labels(pages, root / args.labels)
    for p in problems:
        print(p)
    print(f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
