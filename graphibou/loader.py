"""Where the graphs live and how to read one of them."""
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
# The other graphs, each in a folder that carries its name.
GRAPHS_DIR = ROOT / "graphs"
BUILD_DIR = ROOT / "build"

LANGUAGES = ("en", "fr")


@dataclass(frozen=True)
class Source:
    """One graph: its folder, its page and the settings that are its own."""

    name: str
    title: str
    folder: Path
    output: Path
    # Nodes that gather a whole progression: they keep every step in
    # `requires`, even when a step already leads to another.
    gathering: frozenset[str] = frozenset()

    @property
    def nodes_dir(self) -> Path:
        return self.folder / "nodes"

    @property
    def topics_file(self) -> Path:
        return self.folder / "topics.yaml"


# The graph of this project, which the commands read unless told otherwise.
MAIN = Source("graphibou", "Graphibou", ROOT / "data", BUILD_DIR / "index.html")


def read_yaml(path: Path) -> Any:
    """Parse one YAML file. Raises yaml.YAMLError if it is malformed."""
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def graph_names() -> list[str]:
    """The names of the graphs, the main one first."""
    return [MAIN.name] + sorted(path.parent.name for path in GRAPHS_DIR.glob("*/config.yaml"))


def load_source(name: str) -> Source:
    """Return the graph called `name`, with the settings of its config.yaml. Stops if they are malformed."""
    if name == MAIN.name:
        return MAIN
    folder = GRAPHS_DIR / name
    config = read_yaml(folder / "config.yaml")
    if not isinstance(config, dict) or set(config) - {"title", "gathering"}:
        raise SystemExit(f"{name}/config.yaml: must have a 'title' and may have 'gathering', and nothing else")
    title, gathering = config.get("title"), config.get("gathering", [])
    if not isinstance(title, str) or not title.strip():
        raise SystemExit(f"{name}/config.yaml: 'title' is missing or empty")
    if not isinstance(gathering, list) or not all(isinstance(node_id, str) for node_id in gathering):
        raise SystemExit(f"{name}/config.yaml: 'gathering' must be a list of node ids")
    return Source(name, title, folder, BUILD_DIR / name / "index.html", frozenset(gathering))


def load_nodes(source: Source) -> dict[str, Any]:
    """Node id -> content of its file, unchecked. Run the validator to check it."""
    return {path.stem: read_yaml(path) for path in sorted(source.nodes_dir.glob("*.yaml"))}


def load_topics(source: Source) -> dict[str, Any]:
    """Topic id -> its labels by language, unchecked."""
    topics = read_yaml(source.topics_file)
    return topics if isinstance(topics, dict) else {}
