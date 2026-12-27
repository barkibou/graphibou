"""List the texts that write a notation their node does not have below it.

The text of a node is written for a teacher, so a sign in it does not create
an edge, and no line of this list is an error. Each one is a question for the
author and the reviewer: can the idea be understood without that notation? If
it cannot, the node needs the edge.
"""
from graphibou import check
from graphibou.loader import Source


def keep_nodes(lines: list[str], node_ids: list[str]) -> list[str]:
    """Keep the lines of the given nodes, or every line when none is given."""
    return [line for line in lines if not node_ids or line.split(":", 1)[0] in node_ids]


def main(source: Source, node_ids: list[str]) -> int:
    topics, _ = check.load_topics(source)
    graph, by_example, nodes, _, _ = check.load_graph(source, topics)
    notations = frozenset(node_id for node_id, data in nodes.items() if data.get("kind") == "notation")
    names = {node_id: check.case_names(data) for node_id, data in nodes.items()}
    ancestors, _ = check.check_graph(graph, by_example, names, notations, source.gathering)
    if ancestors is None:
        print("The graph could not be read: run `uv run graphibou check` first.")
        return 1
    unknown = [node_id for node_id in node_ids if node_id not in graph]
    if unknown:
        print(f"unknown node(s): {', '.join(unknown)}")
        return 1
    unrequired_notations = keep_nodes(check.find_unrequired_notations(graph, by_example, nodes, *ancestors), node_ids)
    if not unrequired_notations:
        where = "these nodes" if node_ids else "the graph"
        print(f"No text of {where} writes a notation that its node does not have below it.")
        return 0
    print("\n".join(unrequired_notations))
    print(f"\n{len(unrequired_notations)} text(s). None is an error: ask of each whether the idea can be understood without the notation.")
    return 0
