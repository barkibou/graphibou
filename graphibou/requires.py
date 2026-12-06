"""Say whether ideas are available to a node, through what it requires.

The validator finds a missing prerequisite only when it shows as a written
sign. For an idea that a text relies on in words, such as a half or a right
angle, this answers whether the node already has it below it.
"""
from collections import deque
from typing import Any

from graphibou.loader import load_nodes
from graphibou.validate import Graph


def graph_of(nodes: dict[str, Any]) -> Graph:
    """Node id -> ids of the nodes it requires, taken from unchecked node files."""
    return {
        node_id: [r for r in data["requires"] if isinstance(r, str)]
        for node_id, data in nodes.items()
        if isinstance(data, dict) and isinstance(data.get("requires"), list)
    }


def shortest_path(graph: Graph, start: str, goal: str) -> list[str] | None:
    """Return the shortest chain of requires edges from `start` to `goal`, or None."""
    trails: deque[list[str]] = deque([[start]])
    seen = {start}
    while trails:
        trail = trails.popleft()
        for req in graph.get(trail[-1], []):
            if req == goal:
                return trail + [req]
            if req not in seen:
                seen.add(req)
                trails.append(trail + [req])
    return None


def main(node_id: str, ideas: list[str]) -> int:
    graph = graph_of(load_nodes())
    unknown = [n for n in [node_id] + ideas if n not in graph]
    if unknown:
        print(f"unknown node(s): {', '.join(unknown)}")
        return 1
    for other in ideas:
        if other == node_id:
            print(f"same {other} is the node itself")
            continue
        path = shortest_path(graph, node_id, other)
        if path is None:
            print(f"no   {other} is not available to {node_id}")
        elif len(path) == 2:
            print(f"yes  {node_id} requires {other} directly")
        else:
            print(f"yes  {' -> '.join(path)}")
    return 0
