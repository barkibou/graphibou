"""Validate the graph: the node files, the topics and the edges."""
import re
from typing import Any, TypeGuard

import yaml

from graphibou.loader import LANGUAGES, MAIN, Source, read_yaml

FIELDS = ("label", "description", "examples", "requires")
# Optional fields written by language, and the other optional fields.
OPTIONAL_TEXT_FIELDS = ("aliases", "notes")
OPTIONAL_FIELDS = OPTIONAL_TEXT_FIELDS + ("non-examples", "kind", "topics", "flags", "sources")
# The fields that hold cases, each with the name of one of its cases: the
# examples, which fit the idea, then the non-examples, which do not.
CASE_FIELDS = (("examples", "example"), ("non-examples", "non-example"))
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
# A reference to a node in a note: its id between backticks.
NOTE_REFERENCE = re.compile(r"`([^`]*)`")

# Written signs in `description` or `examples`, each with the node of its notation.
# A sign in the text does not create an edge, since the text is written for a
# teacher: these are what `graphibou show notations` reports, for a reader to judge.
# Digits are not among them: numbers are written in digits everywhere.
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
# Node id -> for each of its examples in turn, then for each of its
# non-examples, the ids of the nodes that it requires on top of the node's own.
ExampleRequires = dict[str, list[list[str]]]
# Node id -> the name of each of them, in the same order: "example 2", "non-example 1".
CaseNames = dict[str, list[str]]
# Node id -> everything it requires, directly or not.
Ancestors = dict[str, set[str]]
Nodes = dict[str, dict[str, Any]]


def language_specific(source: Source) -> dict[str, tuple[str, ...]]:
    """LANGUAGE_SPECIFIC for the main graph, whose nodes it names, and nothing for the others."""
    return LANGUAGE_SPECIFIC if source == MAIN else {}


def is_text(value: object) -> TypeGuard[str]:
    return isinstance(value, str) and bool(value.strip())


def description_text(data: dict[str, Any], lang: str) -> str:
    """Return the `description` of a node in `lang`, or nothing."""
    desc = data.get("description")
    return desc[lang] if isinstance(desc, dict) and is_text(desc.get(lang)) else ""


def cases(data: dict[str, Any]) -> list[tuple[str, Any]]:
    """Return the examples of a node, then its non-examples, each under its name, from an unchecked file."""
    return [
        (f"{name} {number}", case)
        for field, name in CASE_FIELDS
        if isinstance(data.get(field), list)
        for number, case in enumerate(data[field], start=1)
    ]


def case_names(data: dict[str, Any]) -> list[str]:
    """Return the name of each example of a node in turn, then of each non-example."""
    return [name for name, _ in cases(data)]


def example_texts(data: dict[str, Any], lang: str) -> list[str]:
    """Return the text in `lang` of each example of a node in turn, then of each non-example.

    Nothing stands for one without a text in `lang`.
    """
    return [case[lang] if isinstance(case, dict) and is_text(case.get(lang)) else "" for _, case in cases(data)]


def intro_text(data: dict[str, Any], lang: str) -> str:
    """Return the combined `description`, `examples` and `non-examples` of a node in `lang`."""
    return " ".join(t for t in [description_text(data, lang)] + example_texts(data, lang) if t)


def example_requires(data: dict[str, Any]) -> list[list[str]]:
    """Return what each example of a node requires of its own, in turn, then each non-example.

    Read from an unchecked file.
    """
    return [
        [r for r in case["requires"] if isinstance(r, str)]
        if isinstance(case, dict) and isinstance(case.get("requires"), list) else []
        for _, case in cases(data)
    ]


def learning_graph(graph: Graph, by_example: ExampleRequires) -> Graph:
    """Return the graph that follows what the nodes require and what their examples require."""
    return {
        node_id: list(dict.fromkeys(requires + [r for reqs in by_example.get(node_id, []) for r in reqs]))
        for node_id, requires in graph.items()
    }


def check_examples(value: object, languages: tuple[str, ...], field: str = "examples", name: str = "example") -> list[str]:
    """Check the examples of one node, or its non-examples: a list, each one written in `languages`.

    An example may list in `requires` the nodes that it needs and the idea does not.
    """
    if not isinstance(value, list) or not value:
        return [f"'{field}' must be a non-empty list of {name}s, each with entries by language ({', '.join(LANGUAGES)})"]
    problems: list[str] = []
    for number, example in enumerate(value, start=1):
        if not isinstance(example, dict):
            problems.append(f"{name} {number} must have entries by language ({', '.join(LANGUAGES)})")
            continue
        for key in sorted(str(k) for k in set(example) - set(LANGUAGES) - {"requires"}):
            problems.append(f"{name} {number} has unknown entry '{key}'")
        if "requires" in example:
            requires = example["requires"]
            if not isinstance(requires, list) or not requires or not all(isinstance(r, str) for r in requires):
                problems.append(f"{name} {number}: 'requires' must be a non-empty list of node ids, or left out")
            elif len(set(requires)) != len(requires):
                problems.append(f"{name} {number}: 'requires' lists a node twice")
        for lang in LANGUAGES:
            if lang not in languages:
                if lang in example:
                    problems.append(f"{name} {number} is given in '{lang}', but LANGUAGE_SPECIFIC in check.py lists this node as {'/'.join(languages)} only")
            elif not is_text(example.get(lang)):
                problems.append(f"{name} {number} is missing or empty in '{lang}'")
    return problems


def check_fields(data: dict[str, Any], languages: tuple[str, ...], topics: set[str]) -> list[str]:
    """Check the fields of one node, which must be written in `languages`."""
    problems = [f"missing field '{f}'" for f in FIELDS if f not in data]
    for field in ("label", "description"):
        if field not in data:
            continue
        value = data[field]
        if not isinstance(value, dict):
            problems.append(f"'{field}' must have entries by language ({', '.join(LANGUAGES)})")
            continue
        for lang in sorted(set(value) - set(LANGUAGES)):
            problems.append(f"'{field}' has unknown language '{lang}'")
        for lang in LANGUAGES:
            if lang not in languages:
                if lang in value:
                    problems.append(f"'{field}.{lang}' is given, but LANGUAGE_SPECIFIC in check.py lists this node as {'/'.join(languages)} only")
                continue
            if not is_text(value.get(lang)):
                problems.append(f"'{field}.{lang}' is missing or empty")
    for field, name in CASE_FIELDS:
        if field in data:
            problems += check_examples(data[field], languages, field, name)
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
    # Operator typography in description, examples and non-examples.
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
                    problems.append(f"unknown topic '{topic}', not in topics.yaml")
    requires = data.get("requires")
    if isinstance(requires, list) and len(set(map(str, requires))) != len(requires):
        problems.append("'requires' lists a node twice")
    return problems


def load_topics(source: Source) -> tuple[set[str], list[str]]:
    """Read the topics file. Return the topic ids and the problems found in it."""
    name = source.topics_file.name
    try:
        data = read_yaml(source.topics_file)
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


def load_graph(source: Source, topics: set[str]) -> tuple[Graph, ExampleRequires, Nodes, set[str], list[str]]:
    """Read every node file.

    Return the graph of what the nodes require, what their examples require,
    the parsed node dicts, the topics used by at least one node, and the
    problems found in the files.
    """
    graph: Graph = {}
    by_example: ExampleRequires = {}
    nodes: Nodes = {}
    used_topics: set[str] = set()
    errors: list[str] = []
    specific = language_specific(source)
    for path in sorted(source.nodes_dir.glob("*")):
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
        languages = specific.get(node_id, LANGUAGES)
        errors.extend(f"{path.name}: {p}" for p in check_fields(data, languages, topics))
        tagged = data.get("topics")
        if isinstance(tagged, list):
            used_topics.update(t for t in tagged if isinstance(t, str))
        requires = data.get("requires")
        if isinstance(requires, list) and all(isinstance(r, str) for r in requires):
            graph[node_id] = requires
            by_example[node_id] = example_requires(data)
        elif "requires" in data:
            errors.append(f"{path.name}: 'requires' must be a list of node ids")
    for node_id, languages in specific.items():
        if not (source.nodes_dir / f"{node_id}.yaml").exists():
            errors.append(f"LANGUAGE_SPECIFIC lists '{node_id}', which has no node file")
        if not languages or set(languages) - set(LANGUAGES) or set(languages) == set(LANGUAGES):
            errors.append(f"LANGUAGE_SPECIFIC['{node_id}'] must be a strict, non-empty subset of {LANGUAGES}")
    return graph, by_example, nodes, used_topics, errors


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


def ancestors_of(graph: Graph) -> Ancestors:
    """Map each node to everything it requires, directly or not. Needs an acyclic graph."""
    ancestors: Ancestors = {}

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


def writes(notation: str, idea: str, graph: Graph, notations: frozenset[str]) -> bool:
    """Tell whether `notation` is a notation node that writes `idea`.

    It does when it requires `idea` directly and `idea` is not a notation
    itself, as `multiplication-notation` writes `multiplication`.
    """
    return notation in notations and idea not in notations and idea in graph[notation]


def check_graph(
    graph: Graph, by_example: ExampleRequires, names: CaseNames, notations: frozenset[str],
    gathering: frozenset[str] = frozenset(),
) -> tuple[tuple[Ancestors, Ancestors] | None, list[str]]:
    """Return the ancestors (or None if broken/cyclic) and problems with the edges.

    The ancestors come twice: through what the nodes require alone, which is
    the graph of the ideas, and through what the nodes and their examples
    require, which is the graph of what is learned before what.

    Checks unknown references, cycles, redundant edges, and connectivity.
    A node may list an idea beside the notation that writes it: the notation
    does not make the idea redundant. A node of `gathering` keeps all its edges.
    """
    errors: list[str] = []
    for node_id, requires in graph.items():
        for req in requires:
            if req == node_id:
                errors.append(f"{node_id}: requires itself")
            elif req not in graph:
                errors.append(f"{node_id}: requires unknown node '{req}'")
        for name, reqs in zip(names.get(node_id, []), by_example.get(node_id, [])):
            for req in reqs:
                if req == node_id:
                    errors.append(f"{node_id}: {name} requires the node itself")
                elif req not in graph:
                    errors.append(f"{node_id}: {name} requires unknown node '{req}'")
    if errors:
        return None, errors

    learning = learning_graph(graph, by_example)
    cycle = find_cycle(learning)
    if cycle:
        return None, ["cycle: " + " -> ".join(cycle)]

    ideas = ancestors_of(graph)
    learned = ancestors_of(learning)
    for node_id, requires in graph.items():
        for req in requires:
            via = [
                other
                for other in requires
                if other != req and req in ideas[other] and not writes(other, req, graph, notations)
            ]
            if via and node_id not in gathering:
                errors.append(f"{node_id}: '{req}' is redundant, already required through '{via[0]}'")
        # An example lists only what the node does not already bring to it.
        for name, reqs in zip(names.get(node_id, []), by_example.get(node_id, [])):
            for req in reqs:
                if req in requires:
                    errors.append(f"{node_id}: {name} requires '{req}', which the node already requires")
                    continue
                via = [other for other in requires if req in learned[other]]
                if via:
                    errors.append(f"{node_id}: {name} requires '{req}', already required through '{via[0]}' of the node")
                    continue
                via = [other for other in reqs if other != req and req in learned[other]]
                if via:
                    errors.append(f"{node_id}: {name} requires '{req}', already required through '{via[0]}' of the same {name.split()[0]}")
    return (ideas, learned), errors + check_connected(learning)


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


def check_note(note: str, ids: set[str]) -> list[str]:
    """Return what is wrong with the references of one note.

    A note names another node by its id between backticks. So what stands
    between backticks is a node, and the id of a node does not stand
    without them. An id of one word cannot be told from the word, and is
    not looked for outside backticks.
    """
    if note.count("`") % 2:
        return ["has a backtick that is not closed"]
    named = NOTE_REFERENCE.findall(note)
    bare = ID_LIKE.findall(NOTE_REFERENCE.sub(" ", note))
    return (
        [f"names `{word}`, which is not a node" for word in named if word not in ids]
        + [f"names '{word}' without backticks" for word in bare if word in ids]
    )


def check_note_references(nodes: Nodes) -> list[str]:
    """Return the notes whose references to other nodes are not well written."""
    ids = set(nodes)
    errors: list[str] = []
    for node_id, data in nodes.items():
        notes = data.get("notes")
        if not isinstance(notes, dict):
            continue
        for lang, texts in notes.items():
            if not isinstance(texts, list):
                continue
            for text in texts:
                if is_text(text):
                    errors.extend(f"{node_id}: a note ({lang}) {problem}" for problem in check_note(text, ids))
    return errors


def check_notation_rules(graph: Graph) -> list[str]:
    """Check that each notation of NOTATION_RULES has its node."""
    return [
        f"NOTATION_RULES lists '{req_node}', which has no node file"
        for _, req_node, _ in NOTATION_RULES
        if req_node not in graph
    ]


def find_unrequired_notations(
    graph: Graph, by_example: ExampleRequires, nodes: Nodes, ideas: Ancestors, learned: Ancestors,
) -> list[str]:
    """List the texts that write a notation their node does not have below it.

    One line for each text, a `description`, an example or a non-example, with every such
    notation it writes. None of them is an error: the text is written for a
    teacher, and a node requires a notation only when its idea cannot be
    understood without it. A sign in a `description` is looked for in what
    the node requires, in the graph of the ideas. A sign in an example is
    also looked for in what that example requires, and in the examples of the
    nodes below.
    """
    found: list[str] = []
    for node_id, requires in graph.items():
        data = nodes.get(node_id)
        if not data:
            continue
        description = " ".join(description_text(data, lang) for lang in LANGUAGES)
        examples = [" ".join(texts) for texts in zip(*(example_texts(data, lang) for lang in LANGUAGES))]
        # What each example can use: the node's prerequisites and its own, with all that is learned before them.
        within = [
            set[str]().union(*({req} | learned[req] for req in requires + reqs))
            for reqs in by_example.get(node_id, [])
        ]
        rules = [rule for rule in NOTATION_RULES if rule[1] != node_id and rule[1] in graph]
        in_description = [
            f"{what} without '{req_node}'" + (" (only examples lead to it)" if req_node in learned[node_id] else "")
            for pattern, req_node, what in rules
            if req_node not in ideas[node_id] and pattern.search(description)
        ]
        if in_description:
            found.append(f"{node_id}: the description writes {', '.join(in_description)}")
        for name, text, available in zip(case_names(data), examples, within):
            in_example = [
                f"{what} without '{req_node}'"
                for pattern, req_node, what in rules
                if req_node not in available and pattern.search(text)
            ]
            if in_example:
                found.append(f"{node_id}: {name} writes {', '.join(in_example)}")
    return found


def main(source: Source) -> int:
    topics, topic_errors = load_topics(source)
    graph, by_example, nodes, used_topics, file_errors = load_graph(source, topics)
    unused_errors = [
        f"{source.topics_file.name}: topic '{topic}' is not used by any node"
        for topic in sorted(topics - used_topics)
    ]
    gathering_errors = [
        f"config.yaml: 'gathering' lists '{node_id}', which has no node file"
        for node_id in sorted(source.gathering - set(nodes))
    ]
    notations = frozenset(node_id for node_id, data in nodes.items() if data.get("kind") == "notation")
    names = {node_id: case_names(data) for node_id, data in nodes.items()}
    ancestors, edge_errors = check_graph(graph, by_example, names, notations, source.gathering)
    unrequired_notations = find_unrequired_notations(graph, by_example, nodes, *ancestors) if ancestors is not None else []
    learning = learning_graph(graph, by_example)
    errors = (
        topic_errors
        + unused_errors
        + file_errors
        + edge_errors
        + check_strategies(learning, nodes)
        + check_labels(nodes)
        + check_note_references(nodes)
        + (check_notation_rules(graph) if source == MAIN else [])
        + gathering_errors
    )
    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} problem(s) found")
        return 1
    edges = sum(len(requires) for requires in learning.values())
    by_examples = edges - sum(len(requires) for requires in graph.values())
    print(f"OK: {len(graph)} nodes, {edges} edges ({by_examples} of them required by examples only), {len(topics)} topics")
    if unrequired_notations:
        print(f"{len(unrequired_notations)} text(s) write a notation their node does not have below it: uv run graphibou show notations")
    return 0

