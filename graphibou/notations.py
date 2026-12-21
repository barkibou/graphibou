"""List the texts that write a notation their node does not have below it.

The text of a node is written for a teacher, so a sign in it does not create
an edge, and no line of this list is an error. Each one is a question for the
author and the reviewer: can the idea be understood without that notation? If
it cannot, the node needs the edge.
"""
from graphibou import validate


def main() -> int:
    topics, _ = validate.load_topics()
    graph, by_example, nodes, _, _ = validate.load_graph(topics)
    notations = frozenset(node_id for node_id, data in nodes.items() if data.get("kind") == "notation")
    ancestors, _ = validate.check_graph(graph, by_example, notations)
    if ancestors is None:
        print("The graph could not be read: run `uv run graphibou validate` first.")
        return 1
    written = validate.written_notations(graph, by_example, nodes, *ancestors)
    if not written:
        print("No text writes a notation that its node does not have below it.")
        return 0
    print("\n".join(written))
    print(f"\n{len(written)} text(s). None is an error: ask of each whether the idea can be understood without the notation.")
    return 0
