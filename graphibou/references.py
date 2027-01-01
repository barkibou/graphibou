"""Reading notes on sources, in `references/`.

Each file of notes starts with a header that identifies one source. The
source itself is not kept in the repository, and nothing here downloads it.
"""
import re
from pathlib import Path
from typing import Any

import yaml

from graphibou.loader import INSTALLED, ROOT

REFERENCES_DIR = ROOT / "references"
INDEX_FILE = REFERENCES_DIR / "README.md"
NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
HEADER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
HEADER_FIELDS = ("title", "authors", "year", "url", "license")
# The sha256 of the file that was read, when the source is a file.
OPTIONAL_HEADER_FIELDS = ("sha256",)
SHA256 = re.compile(r"^[0-9a-f]{64}$")
# A link of the index to a file of the folder.
INDEX_LINK = re.compile(r"\]\(([^)/#:]+\.md)\)")


def read_header(text: str) -> dict[str, Any] | str:
    """Return the header of a file of notes, or what keeps it from being read."""
    match = HEADER.match(text)
    if match is None:
        return "must start with a header between two lines of ---"
    try:
        header = yaml.safe_load(match.group(1))
    except yaml.YAMLError as error:
        return f"the header is not valid YAML ({error})".replace("\n", " ")
    return header if isinstance(header, dict) else "the header must give each field with its value"


def notes_files() -> list[Path]:
    """Return the files of notes, which are all the markdown files but the index."""
    if not REFERENCES_DIR.is_dir():
        return []
    return sorted(path for path in REFERENCES_DIR.glob("*.md") if path.is_file() and path != INDEX_FILE)


def check_year(year: object) -> bool:
    """Say whether a value is a year, or the words for one that was not found."""
    return year == "not found" or (isinstance(year, int) and not isinstance(year, bool) and year > 0)


def check_header(header: dict[str, Any] | str) -> list[str]:
    """Return what is wrong with the header of one file of notes."""
    if isinstance(header, str):
        return [header]
    problems = [f"the header has no '{field}'" for field in HEADER_FIELDS if field not in header]
    known = set(HEADER_FIELDS) | set(OPTIONAL_HEADER_FIELDS)
    problems += [f"the header has an unknown field '{field}'" for field in sorted(set(header) - known)]
    for field in ("title", "authors", "license"):
        if field in header and not (isinstance(header[field], str) and header[field].strip()):
            problems.append(f"'{field}' must be a text")
    if "year" in header and not check_year(header["year"]):
        problems.append("'year' must be the year as a number, or 'not found'")
    if "url" in header and not (isinstance(header["url"], str) and header["url"].startswith("https://")):
        problems.append("'url' must be an https address")
    if "sha256" in header and not (isinstance(header["sha256"], str) and SHA256.match(header["sha256"])):
        problems.append("'sha256' must be 64 hexadecimal digits")
    return problems


def check_references() -> list[str]:
    """Return what is wrong with the files of notes and with their index."""
    # The notes stay in the repository: an installed package has none to check.
    if INSTALLED or not REFERENCES_DIR.is_dir():
        return []
    index = INDEX_FILE.read_text(encoding="utf-8") if INDEX_FILE.is_file() else ""
    files = notes_files()
    # The sources are not kept here: anything but notes is refused.
    errors = [
        f"references/{path.name}: only files of notes belong here, and not a source or a folder"
        for path in sorted(REFERENCES_DIR.iterdir())
        if path != INDEX_FILE and path not in files and not path.name.startswith(".")
    ]
    names = {path.name for path in files}
    errors += [
        f"references/{INDEX_FILE.name}: links to '{name}', which does not exist"
        for name in sorted(set(INDEX_LINK.findall(index)) - names - {INDEX_FILE.name})
    ]
    for path in files:
        where = f"references/{path.name}"
        if not NAME_PATTERN.match(path.stem):
            errors.append(f"{where}: the name must be lowercase words joined by hyphens")
        errors.extend(f"{where}: {problem}" for problem in check_header(read_header(path.read_text(encoding="utf-8"))))
        if f"({path.name})" not in index:
            errors.append(f"{where}: is not listed in references/{INDEX_FILE.name}")
    return errors
