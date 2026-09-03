#!/usr/bin/env python3
"""Preview the wiki working tree in a browser before pushing.

    python3 tools/preview.py            # serves the repo on http://127.0.0.1:8765 and opens the browser
    python3 tools/preview.py --port 9000 --no-open

Serves the repository root with a no-cache static server; tools/preview/index.html renders
the Markdown pages client-side (marked + mermaid from a CDN), resolving [[wiki links]],
relative image paths, the sidebar and the footer like GitHub does. Edit a page, reload.
Stop with Ctrl+C.
"""
from __future__ import annotations

import argparse
import functools
import http.server
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt: str, *args) -> None:  # keep the terminal quiet
        pass


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-open", action="store_true")
    ns = ap.parse_args(argv)
    url = f"http://127.0.0.1:{ns.port}/tools/preview/index.html#Home"
    handler = functools.partial(NoCacheHandler, directory=str(ROOT))
    with http.server.ThreadingHTTPServer(("127.0.0.1", ns.port), handler) as server:
        print(f"Wiki preview: {url}  (Ctrl+C to stop)")
        if not ns.no_open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
