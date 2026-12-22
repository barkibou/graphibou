"""List the nodes whose ideas changed since another version of the graph.

Removing an edge of a node, or moving it onto its examples, takes it out of
the graph of the ideas, for that node and for every node above it. The
validator cannot say whether one of those nodes relied on it, since it does
not read the text of a node for what it relies on. This lists each node that no longer has, or newly has, an idea below it,
with its description, so that a reader can check.

An edge carries everything below it. The ideas a node lost are all named:
first those nearest to it, then the ones that went with them, since a node
may rely on one of those and not on the nearest.
"""
import subprocess
from collections import Counter
from typing import Any

import yaml

from graphibou.loader import LANGUAGES, NODES_DIR, ROOT, load_nodes
from graphibou.requires import graph_of
from graphibou.validate import Ancestors, Graph, ancestors_of, description_text, find_cycle


def nodes_at(ref: str) -> dict[str, Any]:
    """Node id -> content of its file as it is at the git revision `ref`, unchecked."""
    folder = NODES_DIR.relative_to(ROOT).as_posix()
    listed = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", ref, folder],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.split()
    nodes: dict[str, Any] = {}
    for name in listed:
        if not name.endswith(".yaml"):
            continue
        text = subprocess.run(
            ["git", "show", f"{ref}:{name}"], cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout
        nodes[name.rsplit("/", 1)[-1].removesuffix(".yaml")] = yaml.safe_load(text)
    return nodes


def ideas_below(nodes: dict[str, Any]) -> Ancestors | None:
    """Node id -> everything below it in the graph of the ideas, or None if that graph is broken."""
    graph = graph_of(nodes)
    known: Graph = {node_id: [r for r in requires if r in graph] for node_id, requires in graph.items()}
    return None if find_cycle(known) else ancestors_of(known)


def nearest(lost: set[str], below: Ancestors) -> list[str]:
    """Keep the nodes of `lost` that are not below another one of them."""
    return sorted(n for n in lost if not any(n in below.get(other, set()) for other in lost if other != n))


def describe_ideas(ideas: set[str], below: Ancestors) -> list[str]:
    """The lines that name `ideas`: the nearest first, then the ones that are below those."""
    first = nearest(ideas, below)
    rest = sorted(ideas - set(first))
    return [", ".join(first)] + ([f"and with {'it' if len(first) == 1 else 'them'}: {', '.join(rest)}"] if rest else [])


def count_nodes_by_idea(lost_by_node: dict[str, set[str]]) -> list[str]:
    """One line per idea that some node lost, with the number of nodes that lost it, most nodes first."""
    counts = Counter(idea for lost in lost_by_node.values() for idea in lost)
    return [f"  {idea}: {n} node(s)" for idea, n in sorted(counts.items(), key=lambda item: (-item[1], item[0]))]


def main(ref: str) -> int:
    try:
        before_nodes = nodes_at(ref)
    except subprocess.CalledProcessError as error:
        print(f"cannot read the graph at '{ref}': {error.stderr.strip()}")
        return 1
    now_nodes = load_nodes()
    before, now = ideas_below(before_nodes), ideas_below(now_nodes)
    if before is None or now is None:
        print("the graph has a cycle; run `graphibou validate`")
        return 1
    count = 0
    lost_by_node: dict[str, set[str]] = {}
    for node_id in sorted(set(before) & set(now)):
        lost, gained = before[node_id] - now[node_id], now[node_id] - before[node_id]
        if not lost and not gained:
            continue
        count += 1
        print(node_id)
        if lost:
            lost_by_node[node_id] = lost
            head, *tail = describe_ideas(lost, before)
            print(f"  no longer below it as an idea: {head}")
            for line in tail:
                print(f"    {line}")
        if gained:
            head, *tail = describe_ideas(gained, now)
            print(f"  newly below it as an idea: {head}")
            for line in tail:
                print(f"    {line}")
        data = now_nodes[node_id]
        if isinstance(data, dict):
            for lang in LANGUAGES:
                text = " ".join(description_text(data, lang).split())
                if text:
                    print(f"  {lang}: {text}")
        print()
    print(f"{count} nodes have different ideas below them than at '{ref}'.")
    if lost_by_node:
        print("Ideas that nodes no longer have below them. Read each description for every one of them:")
        for line in count_nodes_by_idea(lost_by_node):
            print(line)
    return 0
