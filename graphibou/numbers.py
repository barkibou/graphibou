"""List the texts whose numbers in digits are not the same in the two languages.

A label, a description, an example or a note says the same thing in each language,
so the numbers written in digits should be the same, in the same order. A
difference is often a slip: a number changed in one language only, or a
calculation corrected in one of them. It can also be meant, as when one
language writes a digit where the other uses a word, so this is a report for
a reader to judge.
"""
import re
from collections import Counter
from typing import Any

from graphibou.check import LANGUAGE_SPECIFIC
from graphibou.loader import LANGUAGES, load_nodes

# A number in digits: groups of three set apart by spaces, as in 12 000, or
# digits in a row, then a decimal part after a point or a comma. An exponent
# is a number of its own, so that 2³ and 2², or cm² and cm³, are told apart.
EXPONENTS = "⁰¹²³⁴⁵⁶⁷⁸⁹"
NUMBER = re.compile(rf"\d{{1,3}}(?:[ \u00a0\u202f]\d{{3}})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?|⁻?[{EXPONENTS}]+")
SPACES = re.compile(r"[ \u00a0\u202f]")
RAISED = str.maketrans(EXPONENTS + "⁻", "0123456789-")


def numbers_in(text: str) -> list[str]:
    """The numbers written in digits in a text, in turn, each in one same writing.

    12 000,5 gives 12000.5, and an exponent is marked as one: 10³ gives 10 and ^3.
    """
    return [
        "^" + found.translate(RAISED) if found[0] in EXPONENTS + "⁻" else SPACES.sub("", found).replace(",", ".")
        for found in NUMBER.findall(text)
    ]


def texts_of(data: dict[str, Any]) -> list[tuple[str, dict[str, str]]]:
    """Each text of a node that is given in every language, under its name: (name, language -> text)."""
    found: list[tuple[str, Any]] = [("label", data.get("label")), ("description", data.get("description"))]
    examples = data.get("examples")
    if isinstance(examples, list):
        found += [(f"example {number}", example) for number, example in enumerate(examples, 1)]
    notes = data.get("notes")
    if isinstance(notes, dict):
        by_lang: list[list[Any]] = [
            entries if isinstance(entries, list) else [] for entries in (notes.get(lang) for lang in LANGUAGES)
        ]
        # Notes are paired by their place. Where a language has more notes, the pairing is unknown.
        if len({len(entries) for entries in by_lang}) == 1:
            found += [
                (f"note {number}", dict(zip(LANGUAGES, entries)))
                for number, entries in enumerate(zip(*by_lang), 1)
            ]
    return [
        (name, {lang: value[lang] for lang in LANGUAGES})
        for name, value in found
        if isinstance(value, dict) and all(isinstance(value.get(lang), str) for lang in LANGUAGES)
    ]


def describe(name: str, by_lang: dict[str, str]) -> list[str]:
    """The lines that say how the numbers of one text differ between the languages, or none."""
    first, second = LANGUAGES
    here, there = numbers_in(by_lang[first]), numbers_in(by_lang[second])
    if here == there:
        return []
    only_here, only_there = Counter(here) - Counter(there), Counter(there) - Counter(here)
    if not only_here and not only_there:
        return [f"  {name}: the same numbers, in another order", f"    {first}: {' '.join(here)}", f"    {second}: {' '.join(there)}"]
    return [f"  {name}:"] + [
        f"    in {lang} only: {' '.join(sorted(only.elements(), key=numbers.index))}"
        for lang, only, numbers in ((first, only_here, here), (second, only_there, there))
        if only
    ]


def main(node_ids: list[str]) -> int:
    nodes = load_nodes()
    unknown = [node_id for node_id in node_ids if node_id not in nodes]
    if unknown:
        print(f"unknown node(s): {', '.join(unknown)}")
        return 1
    count = 0
    for node_id in node_ids or sorted(nodes):
        data = nodes[node_id]
        if not isinstance(data, dict) or node_id in LANGUAGE_SPECIFIC:
            continue
        found = [lines for name, by_lang in texts_of(data) if (lines := describe(name, by_lang))]
        if found:
            count += len(found)
            print(node_id)
            print("\n".join(line for lines in found for line in lines))
    if count:
        print(f"\n{count} text(s) do not write the same numbers in {' and '.join(LANGUAGES)}.")
    else:
        print(f"Every text{' of these nodes' if node_ids else ''} writes the same numbers in {' and '.join(LANGUAGES)}.")
    return 0
