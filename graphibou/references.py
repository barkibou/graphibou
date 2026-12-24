"""Reading notes on sources, in `references/`.

Each file of notes starts with a header that identifies one source. The
source itself is not kept in the repository, and nothing here downloads it.
"""
import re
from pathlib import Path
from typing import Any

import yaml

from graphibou.loader import ROOT

REFERENCES_DIR = ROOT / "references"
INDEX_FILE = REFERENCES_DIR / "README.md"
NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
HEADER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
HEADER_FIELDS = ("title", "authors", "year", "url", "licence")
# The sha256 of the file that was read, when the source is a file.
OPTIONAL_HEADER_FIELDS = ("sha256",)
SHA256 = re.compile(r"^[0-9a-f]{64}$")


def read_header(text: str) -> dict[str, Any] | None:
    """Return the header of a file of notes, or None when it has none that can be read."""
    match = HEADER.match(text)
    if match is None:
        return None
    try:
        header = yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return None
    return header if isinstance(header, dict) else None


def notes_files() -> list[Path]:
    """Return the files of notes, which are all the markdown files but the index."""
    if not REFERENCES_DIR.is_dir():
        return []
    return sorted(path for path in REFERENCES_DIR.glob("*.md") if path != INDEX_FILE)


def check_header(header: dict[str, Any] | None) -> list[str]:
    """Return what is wrong with the header of one file of notes."""
    if header is None:
        return ["must start with a header between two lines of ---"]
    problems = [f"the header has no '{field}'" for field in HEADER_FIELDS if field not in header]
    known = set(HEADER_FIELDS) | set(OPTIONAL_HEADER_FIELDS)
    problems += [f"the header has an unknown field '{field}'" for field in sorted(set(header) - known)]
    for field in ("title", "authors", "licence"):
        if field in header and not (isinstance(header[field], str) and header[field].strip()):
            problems.append(f"'{field}' must be a text")
    if "year" in header and not isinstance(header["year"], int) and header["year"] != "not found":
        problems.append("'year' must be a number, or 'not found'")
    if "url" in header and not (isinstance(header["url"], str) and header["url"].startswith("https://")):
        problems.append("'url' must be an https address")
    if "sha256" in header and not (isinstance(header["sha256"], str) and SHA256.match(header["sha256"])):
        problems.append("'sha256' must be 64 hexadecimal digits")
    return problems


def check_references() -> list[str]:
    """Return what is wrong with the files of notes and with their index."""
    index = INDEX_FILE.read_text(encoding="utf-8") if INDEX_FILE.is_file() else ""
    errors: list[str] = []
    for path in notes_files():
        where = f"references/{path.name}"
        if not NAME_PATTERN.match(path.stem):
            errors.append(f"{where}: the name must be lowercase words joined by hyphens")
        errors.extend(f"{where}: {problem}" for problem in check_header(read_header(path.read_text(encoding="utf-8"))))
        if f"({path.name})" not in index:
            errors.append(f"{where}: is not listed in references/{INDEX_FILE.name}")
    return errors
