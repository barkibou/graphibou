"""Validate the graph: the node files, the topics and the edges."""
import re
from typing import Any

import yaml

from graphibou.loader import LANGUAGES, NODES_DIR, TOPICS_FILE, read_yaml

FIELDS = ("label", "description", "examples", "requires")
# Optional fields written by language, and the other optional fields.
OPTIONAL_TEXT_FIELDS = ("aliases", "notes")
OPTIONAL_FIELDS = OPTIONAL_TEXT_FIELDS + ("kind", "topics", "flags")
# What a node is, when it is not the idea itself: a way of writing an idea
# introduced by another node, or one way of carrying it out among others.
KINDS = ("notation", "strategy")
# Help for finding one's way through the graph: a goal someone would name, a
# conceptual leap that shifts how the learner thinks, a node that must become
# quick and sure, or a node that is more about culture than understanding and
# can be gone around.
FLAGS = ("milestone", "leap", "fluency", "culture")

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


def check_fields(data: dict[str, Any], languages: tuple[str, ...], topics: set[str]) -> list[str]:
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
    for field in OPTIONAL_TEXT_FIELDS:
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
    if "kind" in data and data["kind"] not in KINDS:
        problems.append(f"'kind' must be one of {', '.join(KINDS)}, or left out")
    flags = data.get("flags")
    if flags is not None:
        if not isinstance(flags, list) or not flags or not all(f in FLAGS for f in flags):
            problems.append(f"'flags' must be a non-empty list taken from {', '.join(FLAGS)}")
        else:
            if len(set(flags)) != len(flags):
                problems.append("'flags' lists a flag twice")
            if "leap" in flags and not data.get("notes"):
                problems.append("a conceptual leap needs a note saying what changes")
    tagged = data.get("topics")
    if tagged is not None:
        if not isinstance(tagged, list) or not tagged or not all(isinstance(t, str) for t in tagged):
            problems.append("'topics' must be a non-empty list of topic ids")
        else:
            if len(set(tagged)) != len(tagged):
                problems.append("'topics' lists a topic twice")
            for topic in tagged:
                if topic not in topics:
                    problems.append(f"unknown topic '{topic}', not in {TOPICS_FILE.name}")
    requires = data.get("requires")
    if isinstance(requires, list) and len(set(map(str, requires))) != len(requires):
        problems.append("'requires' lists a node twice")
    return problems


def load_topics() -> tuple[set[str], list[str]]:
    """Read the topics file. Return the topic ids and the problems found in it."""
    name = TOPICS_FILE.name
    try:
        data = read_yaml(TOPICS_FILE)
    except FileNotFoundError:
        return set(), [f"{name}: file not found"]
    except yaml.YAMLError as exc:
        return set(), [f"{name}: invalid YAML ({exc})"]
    if not isinstance(data, dict):
        return set(), [f"{name}: must map each topic id to its labels"]
    errors: list[str] = []
    for topic, labels in data.items():
        if not isinstance(topic, str) or not ID_PATTERN.match(topic):
            errors.append(f"{name}: topic id '{topic}' must be lowercase words joined by hyphens")
        if not isinstance(labels, dict) or set(labels) != set(LANGUAGES) or not all(is_text(v) for v in labels.values()):
            errors.append(f"{name}: topic '{topic}' needs one label per language ({', '.join(LANGUAGES)})")
    return {str(topic) for topic in data}, errors


def load_graph(topics: set[str]) -> tuple[Graph, set[str], set[str], list[str]]:
    """Read every node file.

    Return the graph, the topics used by at least one node, the nodes flagged
    as culture, and the problems found in the files.
    """
    graph: Graph = {}
    used_topics: set[str] = set()
    culture: set[str] = set()
    errors: list[str] = []
    for path in sorted(NODES_DIR.glob("*")):
        node_id = path.stem
        if path.suffix != ".yaml":
            errors.append(f"{path.name}: node files must end in .yaml")
            continue
        if not ID_PATTERN.match(node_id):
            errors.append(f"{path.name}: file name must be lowercase words joined by hyphens")
        try:
            data = read_yaml(path)
        except yaml.YAMLError as exc:
            errors.append(f"{path.name}: invalid YAML ({exc})")
            continue
        if not isinstance(data, dict):
            errors.append(f"{path.name}: must be a mapping of fields")
            continue
        for field in sorted(set(data) - set(FIELDS) - set(OPTIONAL_FIELDS)):
            errors.append(f"{path.name}: unknown field '{field}'")
        languages = LANGUAGE_SPECIFIC.get(node_id, LANGUAGES)
        errors.extend(f"{path.name}: {p}" for p in check_fields(data, languages, topics))
        tagged = data.get("topics")
        if isinstance(tagged, list):
            used_topics.update(t for t in tagged if isinstance(t, str))
        flags = data.get("flags")
        if isinstance(flags, list) and "culture" in flags:
            culture.add(node_id)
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
    return graph, used_topics, culture, errors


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


def check_culture(graph: Graph, culture: set[str]) -> list[str]:
    """Return the nodes that require a culture node without being one themselves."""
    return [
        f"{node_id}: requires '{req}', which is flagged as culture, without being flagged as culture itself"
        for node_id, requires in graph.items()
        if node_id not in culture
        for req in requires
        if req in culture
    ]


def main() -> int:
    topics, topic_errors = load_topics()
    graph, used_topics, culture, file_errors = load_graph(topics)
    unused_errors = [
        f"{TOPICS_FILE.name}: topic '{topic}' is not used by any node"
        for topic in sorted(topics - used_topics)
    ]
    graph_errors = check_graph(graph) + check_culture(graph, culture)
    errors = topic_errors + unused_errors + file_errors + graph_errors
    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} problem(s) found")
        return 1
    edges = sum(len(requires) for requires in graph.values())
    print(f"OK: {len(graph)} nodes, {edges} edges, {len(topics)} topics")
    return 0

