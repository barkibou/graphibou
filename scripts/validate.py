# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml"]
# ///
"""Validate the concept graph in nodes/.

Run with:  uv run scripts/validate.py
"""
import re
import sys
from pathlib import Path
from typing import Any

import yaml

NODES_DIR = Path(__file__).resolve().parent.parent / "nodes"
LANGUAGES = ("en", "fr")
FIELDS = ("label", "description", "examples", "requires")
OPTIONAL_FIELDS = ("aliases", "notes")

# Every node must be written in all LANGUAGES, except the ones listed here,
# which only make sense in some languages. In the other languages such a node
# is skipped and its dependents require its prerequisites instead.
LANGUAGE_SPECIFIC: dict[str, tuple[str, ...]] = {
    # French tens are regular up to soixante-neuf, then irregular.
    "counting-to-69": ("fr",),
    # Soixante-dix has no word of its own in the French of France.
    "counting-to-79": ("fr",),
}
ID_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

# Node id -> ids of the nodes it requires.
Graph = dict[str, list[str]]


def is_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def check_fields(data: dict[str, Any], languages: tuple[str, ...]) -> list[str]:
    """Check the fields of one node, which must be written in `languages`."""
    problems = [f"missing field '{f}'" for f in FIELDS if f not in data]
    for field in ("label", "description", "examples"):
        value = data.get(field)
        if value is None:
            continue
        if not isinstance(value, dict):
            problems.append(f"'{field}' must have entries by language ({', '.join(LANGUAGES)})")
            continue
        for lang in sorted(set(value) - set(LANGUAGES)):
            problems.append(f"'{field}' has unknown language '{lang}'")
        for lang in LANGUAGES:
            if lang not in languages:
                if lang in value:
                    problems.append(f"'{field}.{lang}' is given, but LANGUAGE_SPECIFIC in validate.py lists this node as {'/'.join(languages)} only")
                continue
            entry = value.get(lang)
            if field == "examples":
                if not isinstance(entry, list) or not entry or not all(is_text(e) for e in entry):
                    problems.append(f"'examples.{lang}' must be a non-empty list of sentences")
            elif not is_text(entry):
                problems.append(f"'{field}.{lang}' is missing or empty")
    # Optional fields may cover any subset of the languages.
    for field in OPTIONAL_FIELDS:
        value = data.get(field)
        if value is None:
            continue
        if not isinstance(value, dict) or not value:
            problems.append(f"'{field}' must have entries by language ({', '.join(LANGUAGES)})")
            continue
        for lang, entry in value.items():
            if lang not in LANGUAGES:
                problems.append(f"'{field}' has unknown language '{lang}'")
            elif not isinstance(entry, list) or not entry or not all(is_text(e) for e in entry):
                problems.append(f"'{field}.{lang}' must be a non-empty list of texts")
    requires = data.get("requires")
    if isinstance(requires, list) and len(set(map(str, requires))) != len(requires):
        problems.append("'requires' lists a node twice")
    return problems


def load() -> tuple[Graph, list[str]]:
    """Read every node file. Return the graph and the problems found in the files."""
    graph: Graph = {}
    errors: list[str] = []
    for path in sorted(NODES_DIR.glob("*")):
        node_id = path.stem
        if path.suffix != ".yaml":
            errors.append(f"{path.name}: node files must end in .yaml")
            continue
        if not ID_PATTERN.match(node_id):
            errors.append(f"{path.name}: file name must be lowercase words joined by hyphens")
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            errors.append(f"{path.name}: invalid YAML ({exc})")
            continue
        if not isinstance(data, dict):
            errors.append(f"{path.name}: must be a mapping of fields")
            continue
        for field in sorted(set(data) - set(FIELDS) - set(OPTIONAL_FIELDS)):
            errors.append(f"{path.name}: unknown field '{field}'")
        languages = LANGUAGE_SPECIFIC.get(node_id, LANGUAGES)
        errors.extend(f"{path.name}: {p}" for p in check_fields(data, languages))
        requires = data.get("requires")
        if isinstance(requires, list) and all(isinstance(r, str) for r in requires):
            graph[node_id] = requires
        elif "requires" in data:
            errors.append(f"{path.name}: 'requires' must be a list of node ids")
    for node_id, languages in LANGUAGE_SPECIFIC.items():
        if not (NODES_DIR / f"{node_id}.yaml").exists():
            errors.append(f"LANGUAGE_SPECIFIC lists '{node_id}', which has no node file")
        if not languages or set(languages) - set(LANGUAGES) or set(languages) == set(LANGUAGES):
            errors.append(f"LANGUAGE_SPECIFIC['{node_id}'] must be a strict, non-empty subset of {LANGUAGES}")
    return graph, errors


def find_cycle(graph: Graph) -> list[str] | None:
    """Return the node ids along one cycle, or None if the graph has none."""
    done: set[str] = set()

    def visit(node_id: str, trail: list[str]) -> list[str] | None:
        if node_id in done:
            return None
        if node_id in trail:
            return trail[trail.index(node_id):] + [node_id]
        for req in graph[node_id]:
            cycle = visit(req, trail + [node_id])
            if cycle:
                return cycle
        done.add(node_id)
        return None

    for node_id in graph:
        cycle = visit(node_id, [])
        if cycle:
            return cycle
    return None


def ancestors_of(graph: Graph) -> dict[str, set[str]]:
    """Map each node to everything it requires, directly or not. Needs an acyclic graph."""
    ancestors: dict[str, set[str]] = {}

    def visit(node_id: str) -> set[str]:
        if node_id not in ancestors:
            found: set[str] = set()
            for req in graph[node_id]:
                found |= {req} | visit(req)
            ancestors[node_id] = found
        return ancestors[node_id]

    for node_id in graph:
        visit(node_id)
    return ancestors


def check_graph(graph: Graph) -> list[str]:
    """Return the problems with the edges: unknown references, cycles, redundant edges."""
    errors: list[str] = []
    for node_id, requires in graph.items():
        for req in requires:
            if req == node_id:
                errors.append(f"{node_id}: requires itself")
            elif req not in graph:
                errors.append(f"{node_id}: requires unknown node '{req}'")
    if errors:
        return errors

    cycle = find_cycle(graph)
    if cycle:
        return ["cycle: " + " -> ".join(cycle)]

    ancestors = ancestors_of(graph)
    for node_id, requires in graph.items():
        for req in requires:
            via = [other for other in requires if other != req and req in ancestors[other]]
            if via:
                errors.append(f"{node_id}: '{req}' is redundant, already required through '{via[0]}'")
    return errors


def main() -> int:
    graph, file_errors = load()
    graph_errors = check_graph(graph)
    errors = file_errors + graph_errors
    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} problem(s) found")
        return 1
    edges = sum(len(requires) for requires in graph.values())
    print(f"OK: {len(graph)} nodes, {edges} edges")
    return 0


if __name__ == "__main__":
    sys.exit(main())
