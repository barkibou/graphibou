"""Build a self-contained HTML page to browse a graph."""
import html
import json

from graphibou.loader import ROOT, Source, load_nodes, load_topics

VIEWER_DIR = ROOT / "viewer"

# Placeholders in the template and the script.
STYLE = "/* __STYLE__ */"
SCRIPT = "/* __SCRIPT__ */"
PAGE_TITLE = "__PAGE_TITLE__"
HEADING = "__HEADING__"
DATA = '"__GRAPH_DATA__"'


def fill(text: str, placeholder: str, content: str) -> str:
    if text.count(placeholder) != 1:
        raise SystemExit(f"expected exactly one {placeholder} placeholder in the viewer files")
    return text.replace(placeholder, content)


def main(source: Source) -> int:
    nodes = load_nodes(source)
    graph = {"nodes": nodes, "topics": load_topics(source), "gathering": sorted(source.gathering)}
    # "</" is escaped so node text can never close the surrounding <script> tag.
    data = json.dumps(graph, ensure_ascii=False).replace("</", "<\\/")
    script = fill((VIEWER_DIR / "viewer.js").read_text(encoding="utf-8"), DATA, data)
    page = (VIEWER_DIR / "template.html").read_text(encoding="utf-8")
    for placeholder in (PAGE_TITLE, HEADING):
        page = fill(page, placeholder, html.escape(source.title))
    page = fill(page, STYLE, (VIEWER_DIR / "style.css").read_text(encoding="utf-8"))
    page = fill(page, SCRIPT, script)
    source.output.parent.mkdir(parents=True, exist_ok=True)
    source.output.write_text(page, encoding="utf-8")
    print(f"Wrote {source.output.relative_to(ROOT)} ({len(nodes)} nodes)")
    return 0
