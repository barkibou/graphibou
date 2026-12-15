"""Validate the graph: the node files, the topics and the edges."""
import re
from typing import Any, TypeGuard

import yaml

from graphibou.loader import LANGUAGES, NODES_DIR, TOPICS_FILE, read_yaml

FIELDS = ("label", "description", "examples", "requires")
# Optional fields written by language, and the other optional fields.
OPTIONAL_TEXT_FIELDS = ("aliases", "notes")
OPTIONAL_FIELDS = OPTIONAL_TEXT_FIELDS + ("kind", "topics", "flags", "sources")
# What a node is, when it is not the idea itself: a way of writing an idea
# introduced by another node, or one way of carrying it out among others.
KINDS = ("notation", "strategy")
# Help for finding one's way through the graph: a goal someone would name, a
# conceptual leap that shifts how the learner thinks, or a node that must
# become quick and sure.
FLAGS = ("milestone", "leap", "fluency")

# Every node must be written in all LANGUAGES, except the ones listed here,
# which only make sense in some languages. In the other languages such a node
# is skipped and its dependents require its prerequisites instead.
LANGUAGE_SPECIFIC: dict[str, tuple[str, ...]] = {
    # French tens are regular up to soixante-neuf, then irregular.
    "counting-to-sixty-nine": ("fr",),
    # Soixante-dix has no word of its own in the French of France.
    "counting-to-seventy-nine": ("fr",),
}
ID_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ASCII_MINUS = re.compile(r"\d\s-\s\d")
ASCII_TIMES = re.compile(r"\d\s[xX]\s\d")
# A word written like a node id: lowercase words joined by hyphens.
ID_LIKE = re.compile(r"(?<![\w-])[a-z0-9]+(?:-[a-z0-9]+)+(?![\w-])")
# French number words quoted in English notes. They are written like node ids
# and stand in the notes of both languages, as a reference to a node does.
QUOTED_WORDS = frozenset({
    "dix-sept", "dix-huit", "dix-neuf", "trente-cinq", "soixante-quatorze", "quatre-vingts",
})

# Written signs in `description` or `examples` that imply a notation prerequisite.
# Digits are not among them: numbers are written in digits everywhere, and
# whether a node needs written numbers is said by its `requires`.
NOTATION_RULES: tuple[tuple[re.Pattern[str], str, str], ...] = (
    (re.compile(r"\+"), "addition-notation", "'+'"),
    (re.compile(r"−"), "subtraction-notation", "'−'"),
    (re.compile(r"×"), "multiplication-notation", "'×'"),
    (re.compile(r"÷"), "division-notation", "'÷'"),
    (re.compile(r"="), "equals-sign", "'='"),
    (re.compile(r"[<>]"), "inequality-signs", "'<' or '>'"),
    (re.compile(r"[≤≥]"), "at-most-and-at-least-signs", "'≤' or '≥'"),
    (re.compile(r"\b\d+/\d+\b"), "fraction-notation", "a written fraction"),
    (re.compile(r"\b\d+[.,]\d+\b"), "decimal-notation", "a decimal number"),
    (re.compile(r"%"), "percent-sign", "'%'"),
    # Not after "m": cm² and m³ are names of units, learned long before exponents.
    (re.compile(r"(?<!m)[⁰¹²³⁴-⁹]"), "exponent-notation", "an exponent"),
    (re.compile(r"√"), "square-root-sign", "'√'"),
)

# Node id -> ids of the nodes it requires.
Graph = dict[str, list[str]]
Nodes = dict[str, dict[str, Any]]


def is_text(value: object) -> TypeGuard[str]:
    return isinstance(value, str) and bool(value.strip())


def intro_text(data: dict[str, Any], lang: str) -> str:
    """Return the combined `description` and `examples` of a node in `lang`."""
    texts: list[str] = []
    desc = data.get("description")
    if isinstance(desc, dict) and is_text(desc.get(lang)):
        texts.append(desc[lang])
    exs = data.get("examples")
    if isinstance(exs, list):
        texts.extend(e[lang] for e in exs if isinstance(e, dict) and is_text(e.get(lang)))
    return " ".join(texts)


def check_examples(value: object, languages: tuple[str, ...]) -> list[str]:
    """Check the examples of one node: a list, each example written in `languages`."""
    if value is None:
        return []
    if not isinstance(value, list) or not value:
        return [f"'examples' must be a non-empty list of examples, each with entries by language ({', '.join(LANGUAGES)})"]
    problems: list[str] = []
    for number, example in enumerate(value, start=1):
        if not isinstance(example, dict):
            problems.append(f"example {number} must have entries by language ({', '.join(LANGUAGES)})")
            continue
        for key in sorted(str(k) for k in set(example) - set(LANGUAGES)):
            problems.append(f"example {number} has unknown language '{key}'")
        for lang in LANGUAGES:
            if lang not in languages:
                if lang in example:
                    problems.append(f"example {number} is given in '{lang}', but LANGUAGE_SPECIFIC in validate.py lists this node as {'/'.join(languages)} only")
            elif not is_text(example.get(lang)):
                problems.append(f"example {number} is missing or empty in '{lang}'")
    return problems


def check_fields(data: dict[str, Any], languages: tuple[str, ...], topics: set[str]) -> list[str]:
    """Check the fields of one node, which must be written in `languages`."""
    problems = [f"missing field '{f}'" for f in FIELDS if f not in data]
    for field in ("label", "description"):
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
            if not is_text(value.get(lang)):
                problems.append(f"'{field}.{lang}' is missing or empty")
    problems += check_examples(data.get("examples"), languages)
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
    # Aliases should not duplicate the node's own label.
    labels = data.get("label")
    aliases = data.get("aliases")
    if isinstance(labels, dict) and isinstance(aliases, dict):
        for lang, entry in aliases.items():
            label = labels.get(lang)
            if is_text(label) and isinstance(entry, list):
                low = label.strip().lower()
                for alias in entry:
                    if is_text(alias) and alias.strip().lower() == low:
                        problems.append(f"'aliases.{lang}' duplicates the label '{label}'")
    # Operator typography in description and examples.
    for lang in languages:
        combined = intro_text(data, lang)
        if ASCII_MINUS.search(combined):
            problems.append(f"'{lang}' uses ASCII '-' between digits; use '−'")
        if ASCII_TIMES.search(combined):
            problems.append(f"'{lang}' uses 'x' between digits; use '×'")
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
    # Where a claim of fact from outside mathematics, such as history, comes from.
    sources = data.get("sources")
    if sources is not None:
        if not isinstance(sources, list) or not sources:
            problems.append("'sources' must be a non-empty list of entries with a 'title' and a 'url'")
        else:
            for entry in sources:
                if not isinstance(entry, dict) or set(entry) != {"title", "url"}:
                    problems.append("each entry of 'sources' must have a 'title' and a 'url', and nothing else")
                elif not is_text(entry["title"]) or not is_text(entry["url"]):
                    problems.append("a 'title' or a 'url' in 'sources' is empty")
                elif not entry["url"].startswith("https://"):
                    problems.append(f"the source '{entry['url']}' must be an https address")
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


def load_graph(topics: set[str]) -> tuple[Graph, Nodes, set[str], list[str]]:
    """Read every node file.

    Return the graph, the parsed node dicts, the topics used by at least one
    node, and the problems found in the files.
    """
    graph: Graph = {}
    nodes: Nodes = {}
    used_topics: set[str] = set()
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
        nodes[node_id] = data
        for field in sorted(set(data) - set(FIELDS) - set(OPTIONAL_FIELDS)):
            errors.append(f"{path.name}: unknown field '{field}'")
        languages = LANGUAGE_SPECIFIC.get(node_id, LANGUAGES)
        errors.extend(f"{path.name}: {p}" for p in check_fields(data, languages, topics))
        tagged = data.get("topics")
        if isinstance(tagged, list):
            used_topics.update(t for t in tagged if isinstance(t, str))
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
    return graph, nodes, used_topics, errors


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


def check_connected(graph: Graph) -> list[str]:
    """Return errors if the graph is split into more than one weakly connected component."""
    neighbors: dict[str, set[str]] = {node_id: set(requires) for node_id, requires in graph.items()}
    for node_id, requires in graph.items():
        for req in requires:
            neighbors[req].add(node_id)
    seen: set[str] = set()
    components: list[list[str]] = []
    for start in sorted(graph):
        if start in seen:
            continue
        comp: list[str] = []
        stack = [start]
        while stack:
            node_id = stack.pop()
            if node_id in seen:
                continue
            seen.add(node_id)
            comp.append(node_id)
            stack.extend(neighbors[node_id] - seen)
        components.append(sorted(comp))
    if len(components) <= 1:
        return []
    # Keep the largest component as the main graph and report the rest.
    components.sort(key=lambda comp: (-len(comp), comp[0]))
    return [
        f"{comp[0]}: isolated node (requires nothing and is required by nothing)"
        if len(comp) == 1
        else f"disconnected component ({len(comp)} nodes): {', '.join(comp)}"
        for comp in components[1:]
    ]


def check_graph(graph: Graph) -> tuple[dict[str, set[str]] | None, list[str]]:
    """Return ancestors (or None if broken/cyclic) and problems with the edges.

    Checks unknown references, cycles, redundant edges, and connectivity.
    """
    errors: list[str] = []
    for node_id, requires in graph.items():
        for req in requires:
            if req == node_id:
                errors.append(f"{node_id}: requires itself")
            elif req not in graph:
                errors.append(f"{node_id}: requires unknown node '{req}'")
    if errors:
        return None, errors

    cycle = find_cycle(graph)
    if cycle:
        return None, ["cycle: " + " -> ".join(cycle)]

    ancestors = ancestors_of(graph)
    for node_id, requires in graph.items():
        for req in requires:
            via = [other for other in requires if other != req and req in ancestors[other]]
            if via:
                errors.append(f"{node_id}: '{req}' is redundant, already required through '{via[0]}'")
    return ancestors, errors + check_connected(graph)


def check_strategies(graph: Graph, nodes: Nodes) -> list[str]:
    """Return the non-strategy nodes that require a strategy node."""
    strategies = {n for n, d in nodes.items() if d.get("kind") == "strategy"}
    return [
        f"{node_id}: requires '{req}', which is a strategy, without being a strategy itself"
        for node_id, requires in graph.items()
        if node_id not in strategies
        for req in requires
        if req in strategies
    ]


def check_labels(nodes: Nodes) -> list[str]:
    """Return duplicate labels across nodes in the same language."""
    errors: list[str] = []
    for lang in LANGUAGES:
        seen: dict[str, str] = {}
        for node_id, data in nodes.items():
            labels = data.get("label")
            if not isinstance(labels, dict) or not is_text(labels.get(lang)):
                continue
            key = labels[lang].strip().lower()
            if key in seen:
                errors.append(f"{node_id}: duplicate {lang} label '{labels[lang]}' (same as '{seen[key]}')")
            else:
                seen[key] = node_id
    return errors


def check_note_references(nodes: Nodes) -> list[str]:
    """Return the notes that name a node which does not exist.

    A note refers to a node by its id, in every language alike. So a word
    written like an id that stands in the notes of all the languages of a
    node, and is not a node, is taken to be a reference that is out of date.
    A reference misspelled in one language only is not found.
    """
    errors: list[str] = []
    for node_id, data in nodes.items():
        notes = data.get("notes")
        if not isinstance(notes, dict) or set(notes) != set(LANGUAGES):
            continue
        words = [
            set(ID_LIKE.findall(" ".join(t for t in notes[lang] if is_text(t))))
            if isinstance(notes[lang], list) else set()
            for lang in LANGUAGES
        ]
        for word in sorted(set.intersection(*words) - set(nodes) - QUOTED_WORDS):
            errors.append(f"{node_id}: a note names '{word}', which is not a node")
    return errors


def check_notation(graph: Graph, nodes: Nodes, ancestors: dict[str, set[str]]) -> list[str]:
    """Check that written signs in description/examples have their notation prerequisite."""
    missing = [
        f"NOTATION_RULES lists '{req_node}', which has no node file"
        for _, req_node, _ in NOTATION_RULES
        if req_node not in graph
    ]
    if missing:
        return missing
    errors: list[str] = []
    for node_id in graph:
        data = nodes.get(node_id)
        if not data:
            continue
        combined = " ".join(intro_text(data, lang) for lang in LANGUAGES)
        for pattern, req_node, what in NOTATION_RULES:
            if node_id != req_node and req_node not in ancestors[node_id]:
                if pattern.search(combined):
                    errors.append(f"{node_id}: uses {what} without requiring '{req_node}'")
    return errors


def main() -> int:
    topics, topic_errors = load_topics()
    graph, nodes, used_topics, file_errors = load_graph(topics)
    unused_errors = [
        f"{TOPICS_FILE.name}: topic '{topic}' is not used by any node"
        for topic in sorted(topics - used_topics)
    ]
    ancestors, edge_errors = check_graph(graph)
    notation_errors = check_notation(graph, nodes, ancestors) if ancestors is not None else []
    errors = (
        topic_errors
        + unused_errors
        + file_errors
        + edge_errors
        + check_strategies(graph, nodes)
        + check_labels(nodes)
        + check_note_references(nodes)
        + notation_errors
    )
    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} problem(s) found")
        return 1
    edges = sum(len(requires) for requires in graph.values())
    print(f"OK: {len(graph)} nodes, {edges} edges, {len(topics)} topics")
    return 0

