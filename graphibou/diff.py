"""Say what changed in the graph since another version of it.

The report has two parts. The first says what changed in the files: the
nodes added, removed and renamed, and for each other node touched, its
edges, its kind, its flags, its topics and the fields whose text is no
longer the same. It ends with the nodes whose depth changed. A change
that touches nothing but text shows no edge here, and a renaming that
changes nothing else shows only under "Renamed".

The second part lists the nodes whose ideas changed. Removing an edge of a
node, or moving it onto its examples, takes it out of the graph of the
ideas, for that node and for every node above it. The validator cannot say
whether one of those nodes relied on it, since it does not read the text of
a node for what it relies on. This lists each node that no longer has, or
newly has, an idea below it, with its description, so that a reader can
check.

An edge carries everything below it. The ideas a node lost are all named:
first those nearest to it, then the ones that went with them, since a node
may rely on one of those and not on the nearest.
"""
import re
import subprocess
from collections import Counter
from difflib import SequenceMatcher
from typing import Any

import yaml

from graphibou.check import Ancestors, Graph, ancestors_of, description_text, example_requires, find_cycle
from graphibou.listing import depths
from graphibou.loader import INSTALLED, LANGUAGES, NODES_DIR, ROOT, load_nodes
from graphibou.requires import graph_of, learning_graph_of

# Two files this much alike, one removed and one added, are one node renamed.
SAME_NODE = 0.6
# The fields whose text is compared, in the order of a node file.
TEXT_FIELDS = ("label", "aliases", "description", "examples", "non-examples", "notes", "sources")


def nodes_at(ref: str) -> dict[str, Any]:
    """Node id -> content of its file as it is at the git revision `ref`, unchecked."""
    if INSTALLED:
        raise SystemExit("show diff compares with a git revision: run it from a checkout of the repository")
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


def as_text(data: Any) -> str:
    """The content of a node file as text, in one fixed layout, to compare two of them."""
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=True)


def requirers(nodes: dict[str, Any]) -> dict[str, set[str]]:
    """Node id -> the nodes that require it, themselves or through an example."""
    found: dict[str, set[str]] = {}
    for node_id, requires in learning_graph_of(nodes).items():
        for required in requires:
            found.setdefault(required, set()).add(node_id)
    return found


def find_renames(before: dict[str, Any], now: dict[str, Any]) -> dict[str, str]:
    """Former id -> new id, for each node removed that a node added stands for.

    A node added stands for a node removed when their two files are much
    alike, the most alike first. Failing that, as when the text was rewritten
    too, when it took its place in every node that required it and that is
    still there. Each node is paired at most once.
    """
    removed, added = sorted(set(before) - set(now)), sorted(set(now) - set(before))
    alike = sorted(
        ((SequenceMatcher(None, as_text(before[old]), as_text(now[new])).ratio(), old, new) for old in removed for new in added),
        key=lambda found: (-found[0], found[1], found[2]),
    )
    renames: dict[str, str] = {}
    for ratio, old, new in alike:
        if ratio >= SAME_NODE and old not in renames and new not in renames.values():
            renames[old] = new
    required_before, required_now = requirers(before), requirers(now)
    for old in removed:
        kept = required_before.get(old, set()) & set(now)
        for new in added:
            if kept and old not in renames and new not in renames.values() and kept <= required_now.get(new, set()):
                renames[old] = new
    return renames


def rename_in(value: Any, renames: dict[str, str]) -> Any:
    """Return `value` with each former id replaced by the new one, in the lists of ids and in the texts.

    In a text, an id is replaced where it stands between backticks, or anywhere
    when it has a hyphen. An id of one word, such as `area`, is also a word of
    the language, and is left alone outside backticks.
    """
    if isinstance(value, dict):
        return {key: rename_in(inner, renames) for key, inner in value.items()}
    if isinstance(value, list):
        return [rename_in(inner, renames) for inner in value]
    if not isinstance(value, str):
        return value
    if value in renames:
        return renames[value]
    text = value
    for old, new in renames.items():
        text = text.replace(f"`{old}`", f"`{new}`")
        if "-" in old:
            text = re.sub(rf"(?<![\w-]){re.escape(old)}(?![\w-])", new, text)
    return text


def renamed(nodes: dict[str, Any], renames: dict[str, str]) -> dict[str, Any]:
    """The nodes as they would be had each one already carried its new id."""
    return {renames.get(node_id, node_id): rename_in(data, renames) for node_id, data in nodes.items()}


def ids_in(data: Any, field: str) -> list[str]:
    """The entries of a field that is a list of ids, kinds, flags or topics, from an unchecked file."""
    value = data.get(field) if isinstance(data, dict) else None
    return [v for v in value if isinstance(v, str)] if isinstance(value, list) else []


def by_examples(data: Any) -> list[str]:
    """What the examples of a node require of their own, each id once."""
    reqs = example_requires(data) if isinstance(data, dict) else []
    return list(dict.fromkeys(r for example in reqs for r in example))


def requires_by_place(data: Any) -> dict[int, set[str]]:
    """The place of each example that requires something of its own -> what it requires."""
    reqs = example_requires(data) if isinstance(data, dict) else []
    return {place: set(requires) for place, requires in enumerate(reqs) if requires}


def count_examples(data: Any) -> int:
    """The number of examples of a node. Places are compared only between as many examples."""
    return len(example_requires(data)) if isinstance(data, dict) else 0


def marks(data: Any) -> str:
    """The kind and the flags of a node, between brackets, or nothing."""
    kind = data.get("kind") if isinstance(data, dict) else None
    found = ([kind] if isinstance(kind, str) else []) + ids_in(data, "flags")
    return f"  [{', '.join(found)}]" if found else ""


def describe_new(node_id: str, data: Any) -> list[str]:
    """The lines that present a node added: its marks, what it requires and what its examples add."""
    lines = [f"  {node_id}{marks(data)}", f"    requires: {', '.join(ids_in(data, 'requires')) or 'nothing'}"]
    extra = by_examples(data)
    return lines + ([f"    its examples also require: {', '.join(extra)}"] if extra else [])


def added_and_removed(name: str, before: list[str], now: list[str]) -> list[str]:
    """One line that says which entries a list gained and lost, or no line."""
    gained, lost = [v for v in now if v not in before], [v for v in before if v not in now]
    parts = ([f"added {', '.join(gained)}"] if gained else []) + ([f"removed {', '.join(lost)}"] if lost else [])
    return [f"    {name}: {'; '.join(parts)}"] if parts else []


def text_without_requires(data: Any, field: str, lang: str) -> Any:
    """What a field says in one language. For the examples and the non-examples, their text without what they require."""
    value = data.get(field) if isinstance(data, dict) else None
    if field == "sources":
        return value
    if field in ("examples", "non-examples"):
        return [e.get(lang) if isinstance(e, dict) else e for e in value] if isinstance(value, list) else value
    return value.get(lang) if isinstance(value, dict) else value


def changed_texts(before: Any, now: Any) -> list[str]:
    """One line that names the fields whose text differs, with the languages, or no line."""
    found: list[str] = []
    for field in TEXT_FIELDS:
        langs = [lang for lang in LANGUAGES if text_without_requires(before, field, lang) != text_without_requires(now, field, lang)]
        if langs:
            found.append(field if field == "sources" else f"{field} ({', '.join(langs)})")
    return [f"    text: {', '.join(found)}"] if found else []


def describe_change(before: Any, now: Any) -> list[str]:
    """The lines that say what changed in one node, or none if its two files say the same."""
    kind_before = before.get("kind") if isinstance(before, dict) else None
    kind_now = now.get("kind") if isinstance(now, dict) else None
    moved = (
        ["    its examples: the same requires, on other examples"]
        if set(by_examples(before)) == set(by_examples(now))
        and count_examples(before) == count_examples(now)
        and requires_by_place(before) != requires_by_place(now)
        else []
    )
    return (
        added_and_removed("requires", ids_in(before, "requires"), ids_in(now, "requires"))
        + added_and_removed("its examples require", by_examples(before), by_examples(now))
        + moved
        + ([f"    kind: {kind_before or 'none'} -> {kind_now or 'none'}"] if kind_before != kind_now else [])
        + added_and_removed("flags", ids_in(before, "flags"), ids_in(now, "flags"))
        + added_and_removed("topics", ids_in(before, "topics"), ids_in(now, "topics"))
        + changed_texts(before, now)
    )


def count_edges(nodes: dict[str, Any]) -> tuple[int, int]:
    """The number of edges of the learning graph, and how many of them only examples require."""
    edges = sum(len(requires) for requires in learning_graph_of(nodes).values())
    return edges, edges - sum(len(requires) for requires in graph_of(nodes).values())


def depth_of(nodes: dict[str, Any]) -> dict[str, int]:
    """Node id -> its depth as `graphibou list` gives it, or nothing if the graph has a cycle."""
    graph = learning_graph_of(nodes)
    known: Graph = {node_id: [r for r in requires if r in graph] for node_id, requires in graph.items()}
    return {} if find_cycle(known) else depths(known)


def describe_structure(ref: str, before: dict[str, Any], now: dict[str, Any], renames: dict[str, str]) -> list[str]:
    """The first part of the report: what changed in the files since `ref`, given the nodes renamed."""
    old = renamed(before, renames)
    edges_before, examples_before = count_edges(before)
    edges_now, examples_now = count_edges(now)
    lines = [
        f"Since '{ref}':",
        f"  nodes: {len(before)} -> {len(now)}",
        f"  edges: {edges_before} -> {edges_now} (required by examples only: {examples_before} -> {examples_now})",
        "",
    ]
    added, removed = sorted(set(now) - set(old)), sorted(set(old) - set(now))
    if added:
        lines += [f"Added ({len(added)}):"] + [line for node_id in added for line in describe_new(node_id, now[node_id])] + [""]
    if removed:
        lines += [f"Removed ({len(removed)}):"] + [f"  {node_id}" for node_id in removed] + [""]
    if renames:
        lines += [f"Renamed ({len(renames)}):"] + [f"  {former} -> {new}" for former, new in sorted(renames.items())] + [""]
    changes = {node_id: describe_change(old[node_id], now[node_id]) for node_id in sorted(set(old) & set(now))}
    changes = {node_id: found for node_id, found in changes.items() if found}
    if changes:
        lines += [f"Changed ({len(changes)}):"] + [line for node_id, found in changes.items() for line in [f"  {node_id}"] + found] + [""]
    if not (added or removed or changes):
        lines += ["No node was added or removed, and nothing else changed in a file." if renames else "No file of a node changed.", ""]
    depth_before, depth_now = depth_of(old), depth_of(now)
    deeper = [n for n in sorted(set(depth_before) & set(depth_now)) if depth_before[n] != depth_now[n]]
    if deeper:
        lines += [f"Depth changed ({len(deeper)}):"] + [f"  {n}: {depth_before[n]} -> {depth_now[n]}" for n in deeper] + [""]
    return lines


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
    renames = find_renames(before_nodes, now_nodes)
    print("\n".join(describe_structure(ref, before_nodes, now_nodes, renames)))
    # From here on a node renamed is one node, compared under its new id.
    before_nodes = renamed(before_nodes, renames)
    before, now = ideas_below(before_nodes), ideas_below(now_nodes)
    if before is None or now is None:
        print("the graph has a cycle; run `graphibou check`")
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
