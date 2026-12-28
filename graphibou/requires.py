"""Say whether ideas are available to a node, through what it requires.

The validator does not read the text of a node for what it relies on. For
an idea that a text uses, such as a half or a right angle, this answers
whether the node already has it below it, and for which part of it: the idea
itself, every example, or one example alone.
"""
from collections import deque
from typing import Any

from graphibou.loader import Source, load_nodes
from graphibou.check import CaseNames, ExampleRequires, Graph, case_names, example_requires, learning_graph

# How an edge is written in an answer: required by the node, or by examples only.
BY_NODE = "->"
BY_EXAMPLES = "~>"


def graph_of(nodes: dict[str, Any]) -> Graph:
    """Node id -> ids of the nodes it requires, taken from unchecked node files."""
    return {
        node_id: [r for r in data["requires"] if isinstance(r, str)]
        for node_id, data in nodes.items()
        if isinstance(data, dict) and isinstance(data.get("requires"), list)
    }


def examples_of(nodes: dict[str, Any]) -> ExampleRequires:
    """Node id -> what each of its examples requires of its own, from unchecked node files."""
    return {node_id: example_requires(data) for node_id, data in nodes.items() if isinstance(data, dict)}


def learning_graph_of(nodes: dict[str, Any]) -> Graph:
    """Node id -> ids of the nodes that it or its examples require, from unchecked node files."""
    return learning_graph(graph_of(nodes), examples_of(nodes))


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


def chain(graph: Graph, path: list[str]) -> str:
    """Write a path, with the edges that `graph`, the graph of the ideas, does not hold set apart."""
    parts = [path[0]]
    for before, after in zip(path, path[1:]):
        parts += [BY_NODE if after in graph.get(before, []) else BY_EXAMPLES, after]
    return " ".join(parts)


def answer(graph: Graph, by_example: ExampleRequires, names: CaseNames, node_id: str, idea: str) -> str:
    """Say in one line whether `idea` is available to `node_id`, and to which part of its text."""
    if idea == node_id:
        return f"same  {idea} is the node itself"
    path = shortest_path(graph, node_id, idea)
    if path is not None:
        return f"yes   {chain(graph, path)}"
    learning = learning_graph(graph, by_example)
    # From what the node requires, then also through the examples of the nodes below.
    path = shortest_path({**learning, node_id: graph[node_id]}, node_id, idea)
    if path is not None:
        return f"yes   {chain(graph, path)}  (for every example, not for the idea itself)"
    # From what one example of the node requires.
    found = [
        (name, path)
        for name, reqs in zip(names.get(node_id, []), by_example.get(node_id, []))
        if (path := shortest_path({**learning, node_id: reqs}, node_id, idea)) is not None
    ]
    if found:
        if len(found) == len(by_example[node_id]):
            return f"yes   {chain(graph, found[0][1])}  (for every example, not for the idea itself)"
        return f"yes   {chain(graph, found[0][1])}  (for {', '.join(name for name, _ in found)} only)"
    return f"no    {idea} is not available to {node_id}"


def main(source: Source, node_id: str, ideas: list[str]) -> int:
    nodes = load_nodes(source)
    graph = graph_of(nodes)
    by_example = examples_of(nodes)
    unknown = [n for n in [node_id] + ideas if n not in graph]
    if unknown:
        print(f"unknown node(s): {', '.join(unknown)}")
        return 1
    names = {n: case_names(data) for n, data in nodes.items() if isinstance(data, dict)}
    answers = [answer(graph, by_example, names, node_id, idea) for idea in ideas]
    print("\n".join(answers))
    if any(f" {BY_EXAMPLES} " in line for line in answers):
        print(f"\n{BY_EXAMPLES} marks an edge that only examples require.")
    return 0
