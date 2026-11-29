# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml"]
# ///
"""Build a self-contained HTML page to browse the concept graph.

Run with:  uv run scripts/build_viewer.py
Then open: build/index.html
"""
import json
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
NODES_DIR = ROOT / "nodes"
VIEWER_DIR = ROOT / "viewer"
OUTPUT = ROOT / "build" / "index.html"

# Placeholder in the template or script -> what replaces it.
STYLE = "/* __STYLE__ */"
SCRIPT = "/* __SCRIPT__ */"
DATA = '"__GRAPH_DATA__"'


def load_nodes() -> dict[str, Any]:
    return {
        path.stem: yaml.safe_load(path.read_text(encoding="utf-8"))
        for path in sorted(NODES_DIR.glob("*.yaml"))
    }


def fill(text: str, placeholder: str, content: str) -> str:
    if text.count(placeholder) != 1:
        raise SystemExit(f"expected exactly one {placeholder} placeholder in the viewer files")
    return text.replace(placeholder, content)


def main() -> int:
    nodes = load_nodes()
    # "</" is escaped so node text can never close the surrounding <script> tag.
    data = json.dumps(nodes, ensure_ascii=False).replace("</", "<\\/")
    script = fill((VIEWER_DIR / "viewer.js").read_text(encoding="utf-8"), DATA, data)
    page = (VIEWER_DIR / "template.html").read_text(encoding="utf-8")
    page = fill(page, STYLE, (VIEWER_DIR / "style.css").read_text(encoding="utf-8"))
    page = fill(page, SCRIPT, script)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(page, encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(nodes)} nodes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
