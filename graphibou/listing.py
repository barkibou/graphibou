"""List the nodes, one per line, from the first ones learned to the deepest."""
from typing import Any

from graphibou.loader import LANGUAGES, Source, load_nodes, load_topics
from graphibou.requires import learning_graph_of
from graphibou.check import Graph, find_cycle

# Marks a node that no other node requires yet.
END_MARK = "end"


def depths(graph: Graph) -> dict[str, int]:
    """Map each node to the length of its longest chain of prerequisites. Needs an acyclic graph."""
    found: dict[str, int] = {}

    def visit(node_id: str) -> int:
        if node_id not in found:
            found[node_id] = 1 + max((visit(r) for r in graph.get(node_id, []) if r in graph), default=-1)
        return found[node_id]

    for node_id in graph:
        visit(node_id)
    return found


def texts(data: dict[str, Any], field: str) -> list[str]:
    """Return the entries of a field written by language, in the order of LANGUAGES."""
    value = data.get(field)
    if not isinstance(value, dict):
        return []
    entries: list[str] = []
    for lang in LANGUAGES:
        entry = value.get(lang)
        if isinstance(entry, str):
            entries.append(entry.strip())
        elif isinstance(entry, list):
            entries.extend(e.strip() for e in entry if isinstance(e, str))
    return entries


def line(node_id: str, data: dict[str, Any], depth: int, is_end: bool, with_aliases: bool) -> str:
    """Return the line that describes one node."""
    marks = [data["kind"]] if isinstance(data.get("kind"), str) else []
    flags = data.get("flags")
    if isinstance(flags, list):
        marks.extend(f for f in flags if isinstance(f, str))
    if is_end:
        marks.append(END_MARK)
    parts = [f"{depth:>3}  {node_id} — {' / '.join(texts(data, 'label'))}"]
    if marks:
        parts.append(f"[{', '.join(marks)}]")
    # A name that is the same in both languages is given once.
    aliases = list(dict.fromkeys(texts(data, "aliases"))) if with_aliases else []
    if aliases:
        parts.append(f"(also: {'; '.join(aliases)})")
    return "  ".join(parts)


def main(source: Source, topic: str | None = None, with_aliases: bool = False) -> int:
    topics = load_topics(source)
    if topic is not None and topic not in topics:
        print(f"unknown topic '{topic}'; the topics are: {', '.join(topics)}")
        return 1
    nodes = {n: d for n, d in load_nodes(source).items() if isinstance(d, dict)}
    graph = learning_graph_of(nodes)
    if find_cycle({n: [r for r in reqs if r in graph] for n, reqs in graph.items()}):
        print("the graph has a cycle; run `graphibou check`")
        return 1
    depth = depths(graph)
    required = {req for reqs in graph.values() for req in reqs}
    kept = [
        n for n, d in nodes.items()
        if n in depth and (topic is None or (isinstance(d.get("topics"), list) and topic in d["topics"]))
    ]
    for node_id in sorted(kept, key=lambda n: (depth[n], n)):
        print(line(node_id, nodes[node_id], depth[node_id], node_id not in required, with_aliases))
    print(f"\n{len(kept)} nodes. The number is the depth: the longest chain of prerequisites.")
    print(f"[{END_MARK}] marks a node that nothing requires yet.")
    return 0
