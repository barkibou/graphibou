"""List the nodes whose ideas changed since another version of the graph.

Moving an edge of a node onto its examples takes it out of the graph of the
ideas, for that node and for every node above it. The validator cannot say
whether one of those nodes relied on it, since it sees written signs only.
This lists each node that no longer has, or newly has, an idea below it,
with its description, so that a reader can check.
"""
import subprocess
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
    for node_id in sorted(set(before) & set(now)):
        lost, gained = before[node_id] - now[node_id], now[node_id] - before[node_id]
        if not lost and not gained:
            continue
        count += 1
        print(node_id)
        if lost:
            print(f"  no longer below it as an idea: {', '.join(nearest(lost, before))}")
        if gained:
            print(f"  newly below it as an idea: {', '.join(nearest(gained, now))}")
        data = now_nodes[node_id]
        if isinstance(data, dict):
            for lang in LANGUAGES:
                text = " ".join(description_text(data, lang).split())
                if text:
                    print(f"  {lang}: {text}")
        print()
    print(f"{count} nodes have different ideas below them than at '{ref}'.")
    return 0
