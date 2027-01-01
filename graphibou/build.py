"""Build a self-contained HTML page to browse the graph (build/index.html)."""
import json
from pathlib import Path

from graphibou.loader import INSTALLED, PACKAGE, ROOT, load_nodes, load_topics

EXPLORER_DIR = PACKAGE / "explorer" if INSTALLED else ROOT / "explorer"

# Placeholders in the template and the script.
STYLE = "/* __STYLE__ */"
SCRIPT = "/* __SCRIPT__ */"
DATA = '"__GRAPH_DATA__"'


def fill(text: str, placeholder: str, content: str) -> str:
    if text.count(placeholder) != 1:
        raise SystemExit(f"expected exactly one {placeholder} placeholder in the explorer files")
    return text.replace(placeholder, content)


def main() -> int:
    nodes = load_nodes()
    graph = {"nodes": nodes, "topics": load_topics()}
    # "</" is escaped so node text can never close the surrounding <script> tag.
    data = json.dumps(graph, ensure_ascii=False).replace("</", "<\\/")
    script = fill((EXPLORER_DIR / "explorer.js").read_text(encoding="utf-8"), DATA, data)
    page = (EXPLORER_DIR / "template.html").read_text(encoding="utf-8")
    page = fill(page, STYLE, (EXPLORER_DIR / "style.css").read_text(encoding="utf-8"))
    page = fill(page, SCRIPT, script)
    # A checkout builds at its root, and an installed package where it is run.
    base = Path.cwd() if INSTALLED else ROOT
    output = base / "build" / "index.html"
    output.parent.mkdir(exist_ok=True)
    output.write_text(page, encoding="utf-8")
    print(f"Wrote {output.relative_to(base)} ({len(nodes)} nodes)")
    return 0
