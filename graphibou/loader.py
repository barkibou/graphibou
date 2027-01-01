"""Where the graph data lives and how to read it."""
from pathlib import Path
from typing import Any

import yaml

PACKAGE = Path(__file__).resolve().parent
# The wheel carries `data/` and `explorer/` inside the package (see pyproject.toml).
# In a checkout they are at the root of the repository, beside the package.
INSTALLED = (PACKAGE / "data").is_dir()
# The root of the repository. It means nothing for an installed package.
ROOT = PACKAGE.parent
DATA_DIR = PACKAGE / "data" if INSTALLED else ROOT / "data"
NODES_DIR = DATA_DIR / "nodes"
TOPICS_FILE = DATA_DIR / "topics.yaml"

LANGUAGES = ("en", "fr")


def read_yaml(path: Path) -> Any:
    """Parse one YAML file. Raises yaml.YAMLError if it is malformed."""
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_nodes() -> dict[str, Any]:
    """Node id -> content of its file, unchecked. Run the validator to check it."""
    return {path.stem: read_yaml(path) for path in sorted(NODES_DIR.glob("*.yaml"))}


def load_topics() -> dict[str, Any]:
    """Topic id -> its labels by language, unchecked."""
    topics = read_yaml(TOPICS_FILE)
    return topics if isinstance(topics, dict) else {}
