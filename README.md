# Graphibou

A map of mathematical concepts, connected by "requires" edges: what a student
needs to know before a concept can be introduced to them.

It starts at counting and currently reaches equations, inequalities, formulas,
factoring, square roots, and Pythagoras' theorem, through the four operations,
fractions, decimals, negative numbers, proportionality, powers, and elementary
geometry (angles, areas, volumes, lines, and parallelograms).

The goal is to help students, with or without the help of an LLM, to:

- map what they know,
- identify their gaps,
- plan a path towards a concept or result they want to learn.

The graph is written in English and French.

Browse it at <https://barkibou.github.io/graphibou/>.

## Browsing the graph

The page draws the graph from top to bottom, each concept below what it
requires.

- **Select a concept**, by clicking it or through the search field, to read its
  introduction and to see what it requires (in blue) and what builds on it (in
  orange).
- **Focus** on it, with the Focus button or a double click, to draw only that
  concept with everything before and after it.
- **A dashed link** is one that only examples of the concept need, such as
  the times tables for working out 5 × 2 × 4. The button "Without examples"
  leaves these links out, which shows how the ideas alone depend on each
  other.
- **Choose a topic** in the menu to draw the concepts of that topic alone.
- **Press Milestones** to draw the milestones alone, of the whole graph or of
  the chosen topic.
- **Zoom** with the buttons, or with Ctrl or Cmd and the mouse wheel.

In a view that leaves concepts out, a link may pass through concepts that are
not drawn. Requiring is transitive, so it is still a true link.

The address records the view, so that it can be shared: `?topic=fractions` for
a topic, `?view=milestones` for the milestones, both joined by `&`, and
`#equal-fractions` for the selected concept. The focus and the button
"Without examples" are not recorded.

## Scope

The graph starts with mathematics, as it is learned, from counting upwards.
Other fields that rest on it, such as physics, may follow, and nothing below
says they never will.

- **Ideas, not a school program.** A node is there because something else
  needs it, or because it is a goal in itself. Whether a country teaches it,
  and in which year, does not decide. A note may say where a node falls
  outside a given program.
- **Depth before breadth.** Numbers are the spine: counting, the
  operations, fractions, decimals, negative numbers, letters, equations. A gap
  there blocks everything above it, so it is filled first. A topic to the
  side is opened when the spine calls for it: geometry was, when the number
  line needed length and the product needed area and volume to have a
  meaning. Shapes, angles and Pythagoras' theorem followed for their own
  sake.

Waiting for their own part of the graph:

- **Mass, time and other physical measures**, which belong to physics.
- **Money**, which belongs to economics.

Until those parts exist, a measure has a node only when a number or a shape
needs it, and examples avoid money (see *Style and conventions*).

Not nodes, whatever the field:

- **History, culture and names.** Who found a result, where a sign comes from,
  what a seven-sided polygon is called: these are worth keeping, and they are
  kept in notes, never as nodes. A name has a node only when something else
  needs the idea it names.
- **How to teach.** The graph says what must be known before a concept can be
  introduced, not which lesson or exercise to use.

## What "requires" means

> **A requires B if a learner needs to be familiar with B before A can be introduced to them.**

This is about pedagogical familiarity, not logical foundations. Students meet
objects and procedures long before their rigorous definitions or proofs, so
this graph differs from a formal dependency graph such as mathlib's. Each
node's `description` and `examples` describe that introduction, for a teacher:
a learner who has the node's prerequisites should be able to follow what they
describe without stumbling. Writing the text with digits or signs does not by
itself make them prerequisites: a node requires a notation only when its idea
cannot be understood without it, and an example requires one in its own
`requires` when only that example relies on the writing (see *Style and
conventions*).

Rules that follow from it:

- **Introduce a concept the way a learner first meets it**, which is usually
  the way that needs the fewest prerequisites. The exponential function is
  introduced as extending repeated multiplication, not as a power series.
- **Extensions and richer characterizations are separate nodes.** An idea
  reappears in the graph whenever it extends to new objects or takes on a
  deeper meaning: addition starts with whole numbers, then returns for
  fractions, negative numbers, lengths, and later complex numbers, vectors,
  functions, polynomials, or abelian groups. In the same way, "the exponential
  equals its power series" requires both the exponential and power series.
- **Rigor is a separate node too.** The ε–N definition of a limit requires the
  intuitive notion of a limit, not the other way round.
- **Examples stay inside the prerequisites.** A learner should be able to
  follow what every example describes using only what the node requires and
  what that example requires of its own (next rule).
- **An example can require what the idea does not.** The `requires` of a node
  lists what the idea is made of, in general. Working a concrete case often
  needs more: the times tables to find 5 × 2 × 4, or a way of writing the
  numbers. Such a node goes in the `requires` of each example that needs it,
  and not in that of the node. `multiplying-several-numbers` requires the
  sign × and the two properties it writes down, and its examples require
  `times-tables-2-5-10`.
- **A case inside a description does not count for the node.** A
  `description` may show the idea on a case, as `division` does with twelve
  objects shared among three. What only that case needs, here counting up to
  twelve, is not in the `requires` of the node. It must still be learned
  first: it is already below the node, or an example of the node requires
  it, and an example may take up the same case for that.
- **The same files give two graphs.** The graph of the ideas follows what the
  nodes require. The graph of what is learned first follows what the nodes
  and their examples require. The second gives the order of learning and the
  depth of a node, and it is the one that must be connected and free of
  cycles.
- **A written method requires the facts its steps use as known**, such as
  the addition facts for written addition.
- **Notes do not count.** `notes` are editorial remarks and never create a
  dependency.
- **The graph is a connected DAG.** There are no cycles (a concept cannot
  require itself, directly or indirectly), and all nodes form a single
  component. This is a rule for growing the graph: every change leaves it in
  one piece. A new topic may begin with nodes that require nothing, but it
  comes with the node that ties it to the rest, and that tie is never an
  artificial edge.
- **List only direct prerequisites.** Requiring is transitive: if A requires B
  and B requires C, A already requires C and does not list it. A node still
  lists an idea of its own that reaches it only through the examples of
  another node, since those examples could change. A node may also list an
  idea beside the notation that writes it, as `multiplication` beside
  `multiplication-notation`: the first says what the idea is made of, the
  second how it is written. An example does not list what is already learned
  before the node.
- **Everyday words create an edge only when they carry the idea.** "The next
  number is the one said right after it" relies on *after*, so it requires
  `before-and-after`. "Pointing at the apples, then answering" does not.

## Cutting nodes

Each node holds one atomic idea. When in doubt, split: if a node can be
divided into two things that can be learned, practiced or required
separately, it should be two nodes. Do not split purely mechanical repetitions
of the same idea where nothing new is learned — for instance, ten thousands,
hundred thousands, and millions stay together in `thousands-and-millions`
instead of getting one node each. These rules say where one node ends and the
next begins.

- **Split two ideas that are learned at different times.** Counting a
  collection that is already there and taking five objects out of a box are
  two nodes (`counting-objects`, `making-a-collection`), because the first is
  mastered well before the second.
- **Separate an idea from the ways of writing it and of carrying it out.**
  `addition` is what adding means, `addition-notation` is the sign +, and
  `addition-by-counting-on` is one way of finding a sum. An idea that can be
  understood without writing does not require its notation:
  `grouping-in-tens` speaks of bundles of ten, and `two-digit-numbers` writes
  them. Where a written practice builds on an idea, it is a node of its own,
  and only that node requires the notation: `adding-tens-and-ones-separately`
  is the idea, and `column-addition` writes it down.
- **A boundary case must not set the prerequisites of a whole node.** Counting
  backwards stops at one, so `counting-backwards` does not require `zero`.
  Going on to zero is its own node, `zero-in-counting-sequence`.
- **An example must not bring in a prerequisite the idea does not need.**
  If "the third bead starting from the left" is the only reason a node
  requires `left-and-right`, change the example. Give an example its own
  `requires` only for what no example of the idea could do without, such as
  the facts needed to calculate.
- **No umbrella nodes.** There is no node for "addition in general" that
  gathers the others. Grouping is done by topics.
- **A thin node is fine, an artificial edge is not.** `equals-sign` says
  little on its own, but without it writing subtractions would require
  writing additions, only to get the sign =.
- **Say why in the notes.** When a boundary is a judgment call that could
  reasonably have been drawn differently, a note explains the choice.

## Contributing

`main` is protected; every change goes through a pull request that passes
`uv run graphibou check` and `uv run mypy`. Work in small, focused batches
so each node can be reviewed closely. To see where effort is most useful right
now, check the
[current focus](https://github.com/barkibou/graphibou/issues/26) issue.

## Adding a node

Create `data/nodes/<id>.yaml`. The file name is the node's id: lowercase English
words joined by hyphens. The plain id names the idea itself (`addition`), and
longer ids name what is built on it (`addition-notation`,
`addition-by-counting-on`).

Avoid renaming a node. Its id is what the rest of the world holds on to: the
`requires` lists and notes of other nodes, the address of the node in the
explorer, and anything built on the graph, such as a record of what a student
knows. The first can be fixed in the same change; the others break silently and
cannot be found from here. So choose the id with care, and rename only for a
reason that will not come back. A rename is one pull request with nothing else
in it: the file, every `requires`, and every note in both languages. The
validator finds a missed `requires` and a missed note, since a note names a
node between backticks.

```yaml
label:
  en: Short name of the concept
  fr: Nom court de la notion
aliases:            # optional: other names people search for
  en:
    - Another name
  fr:
    - Un autre nom
kind: notation      # optional: notation or strategy, see below
topics:             # optional: groups the node belongs to, from data/topics.yaml
  - addition
flags:              # optional: milestone, leap or fluency, see below
  - milestone
description:
  en: >
    The introduction: what the concept is, as a learner first meets it.
  fr: >
    L'introduction : ce qu'est la notion, telle qu'un élève la rencontre
    pour la première fois.
examples:
  - en: A first worked example.
    fr: Un premier exemple traité.
  - en: A second one.
    fr: Un deuxième.
    requires:       # optional: what this example needs and the idea does not
      - id-of-a-node-this-example-needs
non-examples:       # optional: cases that do not fit the idea, see below
  - en: A case that looks close and is not one.
    fr: Un cas qui ressemble et qui n'en est pas un.
notes:              # optional: editorial remarks for contributors and teachers
  en:
    - Why this node is cut the way it is.
sources:            # optional: where a claim of fact comes from, see below
  - title: Name of the page or book
    url: https://example.org/page
requires:
  - id-of-a-prerequisite
```

`label`, `description`, `examples` and `requires` are mandatory, in both
languages. Use `requires: []` for a node with no prerequisite.

Each example is written once, in both languages side by side. It may list
under `requires` the nodes that it needs and the idea does not (see *What
"requires" means*).

`non-examples` holds the cases that do not fit: twelve counters that make
no square, in `square-numbers`, or five, which is not a divisor of twelve,
in `divisors`. An idea is known as much by where it stops as by what it
covers, and a rule by the cases where it does not apply. A non-example is
written as an example is, in both languages, and may have its own
`requires`. Every rule about examples holds for it: it stays inside the
prerequisites, and what it requires counts in the order of learning. The
field is optional, and many nodes have no use for it. A non-example is a
true statement about a case; a mistake that learners make goes in `notes`.

A French colon (with a space before it) inside an example or a list item
breaks the YAML unless the whole text is quoted. The validator reports it.

`sources` is for claims of fact that come from outside mathematics, such as a
date or a name in a historical note. A reader cannot check those from the node
itself, so the node says where they come from. The mathematics needs no source.
A source has a `title` and an `https` address, and is the same for both
languages.

A source that a design decision leans on, or that several nodes share, also
gets a file of reading notes in [references/](references/README.md): what it
says, with the page, and what it does not say. A node never points to that
folder in place of its own `sources`.

### Topics

A node can be tagged with one or more topics, which group nodes for browsing
and for choosing what to learn. Topics never create a dependency. The allowed
topics and their labels are listed in `data/topics.yaml`; check that list
before adding a new one. A topic that no node uses is reported as an
error. Tag a node for what its own text is about, not for what it leads to:
`zero` is about quantities, even though it is later used in writing numbers.

### Kinds

Most nodes introduce an idea, and have no `kind`. Two kinds mark nodes that
build on an idea introduced by another node:

- `notation`: a way of writing it, such as the sign + for addition.
- `strategy`: one way of carrying it out among others, such as adding by
  counting on. A node that is not a strategy cannot require one.

A kind says what sort of node this is, where a topic says what it is about.
Like topics, kinds never create a dependency.

### Flags

Flags help someone find their way through the graph. A node can carry several.

- `milestone`: a goal a learner or a teacher would name in itself, such as
  counting to a hundred, as opposed to a step on the way. A method that is
  extended over several nodes carries the flag once, at the node where it is
  complete: written multiplication has it at carrying, not again for longer
  numbers or decimals. Two methods for the same goal each carry it.
- `leap`: a conceptual leap where the learner must move up a level of
  abstraction and treat something as a different sort of thing, such as ten
  ones becoming one ten, a digit's position carrying value, or = becoming a
  relation rather than "the result comes next". A note must say what changes.
  The flag marks a change of meaning, not a difficulty. The same change is not
  flagged twice along one line of nodes, and is flagged on each of two
  separate paths that make it. If the two paths differ only in how the idea
  is written, the idea is missing a node of its own (see *Cutting nodes*).
- `fluency`: a node that must become quick and sure, where the answer comes at
  once without being worked out, such as the times tables. Understanding it
  is not enough, because later written methods use it as a step. The cases
  that the facts and the tables leave out carry it too, such as adding one,
  adding zero, or multiplying by one, by zero or by ten. So do the digits
  and the writing of numbers of up to four digits, which are read at a
  glance; larger numbers are read group by group, by a rule. The first
  counting sequences carry it, up to one hundred, forwards, backwards and
  from any number, since their words are known by heart. The nodes that
  carry the count on past one hundred do not: they give the rule by which
  the same words are said again, and nobody recites those sequences.

Flags do not depend on any school program: what is expected at the end of a
given year is a different question. Like topics and kinds, they never create a
dependency.

### Nodes that exist in one language only

A few nodes only make sense in one language, such as counting up to
soixante-neuf before the irregular French numbers. Write them in that language
only and declare them in `LANGUAGE_SPECIFIC` in `graphibou/check.py`, with
a comment giving the reason. In the other language the node is skipped, and
whatever required it requires its prerequisites instead.

### Style and conventions

- **Languages**: ids, code, and docs are in English. `label`, `description`,
  `examples`, `aliases`, and `notes` are in English and French; write natural
  French rather than translating word for word. Each example carries its text
  in both languages.
- **Spelling & formatting**:
  - American English with SI metric units (`meter`, `parentheses`, `percent`,
    `recognize`, `factor`); put British spellings and terms in `aliases`.
  - Decimals: `2.35` (EN) / `2,35` (FR). Percentages: `30%` (EN) / `30 %` (FR).
    Large numbers: space separator (`45 300`).
  - Unicode operators: `−` (U+2212), `×`, `÷`, `≤`, `≥`, `√`, `…`, `°` — never
    ASCII `-` or `x` between numbers. Quote YAML list items containing `: `.
- **Math & contexts**:
  - `a × b` means *a* groups of *b* (number of times first).
  - In the text of a node, a number is written in words when it is at most
    twenty, or round with a single significant digit (forty, three hundred,
    two thousand), and in digits otherwise (23, 305, 5435). Where the word
    itself is the subject, as in the counting nodes, it stays in words
    whatever its size.
  - In a list or a range of numbers that play the same role, if one is in
    digits, all are (between 24 and 30, the multiples 70, 77 and 84). Numbers
    in different roles keep their own form (34 pencils make three bundles of
    ten).
  - A number that goes with written notation is always in digits: next to a
    sign, a letter or a unit symbol (47 + 38, n = 3, 4 cm), as the value of a
    written expression (n + 3 is 5 + 3, which is 8), and where the written
    number, a digit or a mark on a line is what is spoken of (it is written
    10, 70 ends in 0, the mark 3).
  - The text is written for a teacher, not for the learner, in ordinary
    mathematical writing: 7 × 8 = 56, not "seven times eight is fifty-six".
    A digit or a sign in the text does not create an edge. A node requires a
    notation node as it requires any other, when its idea cannot be
    understood without it (`column-addition` is a way of writing, and
    `addition-by-counting-on` is not); when only an example relies on the
    writing, the edge goes in that example's `requires`.
  - The nodes that a notation node rests on keep the words for it:
    `multiplication` says "three times four", and `multiplication-notation`
    then sets the sign beside those words.
  - In an id, a number is written in digits (`adding-1`), except in the
    counting nodes (`counting-to-a-thousand`) and in `zero`.
  - In algebra, use `n` until `several-letters`; afterwards, pick letters that
    recall the quantity (they may differ between EN and FR, e.g. `l`/`w` vs
    `L`/`l`).
  - Avoid money contexts (currencies vary by country), and prefer everyday
    contexts whose words are the same in every English (marbles, apples,
    books rather than biscuits/cookies or lift/elevator).
- **Notes & sources**:
  - Put learner misconceptions in `notes` (*"The common mistake is…"*), never
    in `description`, `examples` or `non-examples`. A case that does not fit
    the idea, stated as a fact (*"12 is not a square number"*), goes in
    `non-examples`.
  - In a note, name another node by its exact `id` between backticks, in
    both languages: *"The line is in `` `lines` ``."* The validator checks
    that what stands between backticks is a node, and refuses an id of
    several words written without them. The explorer turns the id into a link.
    Backticks are for sentences only: `requires`, `topics`, `kind` and
    `flags` hold bare ids.
  - When a node could look like a `leap` and is left unflagged, explain why in
    `notes` and name where the change is made (*"Not flagged as a leap…"*).
  - History belongs only in `notes` (see *Scope*), and every factual claim
    needs a `sources` entry (`title` + `https://` `url`).

## Tools

The tools are a small Python package, `graphibou`, run with
[uv](https://docs.astral.sh/uv/), which installs what is needed on the first
run.

Check the graph (schema and bilingual parity, typography, graph structure —
cycles, redundant edges, connectivity — strategy rules, note references, and the
headers of the files in `references/`):

```
uv run graphibou check
```

List the nodes, one per line, to see what exists before adding to it. Each
line gives the depth of the node (the longest chain of prerequisites below
it), its id, its labels, its kind and flags, and `end` when nothing requires
it yet. `--aliases` adds the other names, which is where a node that already
exists under another word is found:

```
uv run graphibou list
uv run graphibou list --topic geometry --aliases
```

A note uses the words "not covered" for a gap that could be filled, and other
words for what is left out on purpose. So a search lists the gaps that the
notes name:

```
grep -rn "not covered" data/nodes
```

Check that the ideas a node relies on are available to it. The validator does
not read the text for them. For each idea the text uses, such as a half or a
right angle, write the node, then ask whether it already has the idea below
it:

```
uv run graphibou show requires area-of-a-triangle halves right-angles parallel-lines
```

Each answer is yes, with the chain of nodes that leads there, or no, in which
case the node needs an edge or a different example. A yes says when the idea
is there for the examples and not for the idea of the node itself, or for
some examples only, and the chain then shows with `~>` each edge that only
examples require.

Check the nodes above an edge that moved. Taking an edge off a node, or
moving it onto an example, takes it away as an idea from every node above.
The validator does not see this. So list the nodes whose ideas
are no longer those of `origin/main`, each with its description, and read
whether any of them relied on what it lost:

```
uv run graphibou show diff
uv run graphibou show diff HEAD
```

The revision to compare with is `origin/main` unless another is given.

The report starts with what changed in the files: the numbers of nodes and
of edges, the nodes added, removed and renamed, and for each other node
touched, its edges, its kind, its flags, its topics and the fields whose
text is no longer the same. Then come the nodes whose depth changed. This
is the table a batch is reported with, and it answers two questions that a
reader would otherwise check by hand: whether a change of wording touched
an edge, and whether a renaming changed anything else. A node renamed is
followed under its new id, so that the nodes that require it do not show
as changed.

An edge carries everything below it, so one edge taken away can remove many
ideas. The report names them all for each node: the nearest first, then,
after "and with it", those that went with it. It ends with each idea lost
and the number of nodes that lost it. A node may rely on an idea far down
that list, such as counting, and not on the nearest.

List the texts that write a notation their node does not have below it, such
as a × in a node without `multiplication-notation`:

```
uv run graphibou show notations
uv run graphibou show notations distributivity multiplying-a-sum
```

Node ids keep the list to those nodes, such as the ones of a batch.

No line of that list is an error, since a sign in the text does not create an
edge. Each is a question: can the idea — or, for an example, what that example
shows — be understood without that notation? If not, the edge goes in the
node's `requires`, or in that example's `requires` when only the example
relies on the writing.

List the texts whose numbers in digits are not the same in English and in
French, in a label, a description, an example, a non-example or a note:

```
uv run graphibou show lang-drift
uv run graphibou show lang-drift column-division mixed-numbers
```

A text says the same thing in each language, so a number that stands in one
only is often a slip, such as a calculation corrected in one language. It
can also be meant, as when one language writes a digit where the other uses
a word, or sets a calculation out another way. The report says apart the
texts that write the same numbers in another order, which the order of the
words often explains. An exponent counts as a number of its own, so that 2³
against 2², or cm² against cm³, is listed. Nodes given in one language only
are left out.

Build the explorer, a single HTML page described in "Browsing the graph" above:

```
uv run graphibou build
open build/index.html
```

Type-check the code:

```
uv run mypy
```

On GitHub, every pull request and every push to `main` is validated and
type-checked, the package is built and installed to check that it carries the
graph, and every push to `main` also publishes the explorer
(`.github/workflows/pages.yml`).

### Using the graph from Python

The package carries the graph, so installing it is enough to read the nodes
from another project:

```
pip install git+https://github.com/barkibou/graphibou
```

```python
from graphibou import load_nodes, load_topics

nodes = load_nodes()    # node id -> the content of its YAML file
topics = load_topics()  # topic id -> its labels by language
```

An installed package holds the graph as it was when it was built. `graphibou
check`, `list`, `build` and the reports work on that graph, and `build`
writes `build/index.html` in the current folder. `show diff` compares with a
git revision and needs a checkout.

## Layout

```
data/nodes/      one YAML file per node
data/topics.yaml the list of topics
explorer/        the HTML, CSS and JavaScript of the explorer
graphibou/       the Python tools
references/      reading notes on the sources that design decisions lean on
```

## License

Graphibou is dual-licensed:

- **Code** (`graphibou/`, `explorer/`, and configuration/workflow files):
  [MIT License](LICENSE-CODE).
- **Graph data and documentation** (`data/`, `references/`, `README.md`,
  `AGENTS.md`):
  [Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)](LICENSE-DATA).

An installed package holds the graph data in `graphibou/data/` and the
explorer files in `graphibou/explorer/`. Each keeps the license it has here:
CC BY-SA 4.0 for the first and MIT for the second.

### Contributions and third-party material

By contributing to this repository, you agree to license your contributions
under the licenses above (MIT for code, CC BY-SA 4.0 for graph data and
documentation).

All contributed nodes, texts, and code must be original work, or adapted from
material whose rights holder has released it under a license compatible with
redistribution under Graphibou's licenses:

- **Graph data and documentation** (redistributed under CC BY-SA 4.0):
  CC BY-SA 4.0, CC BY 4.0, CC0 1.0, or public domain (not CC BY-NC, CC BY-ND,
  GFDL, or privately licensed work).
- **Code** (redistributed under MIT): MIT, BSD-2-Clause, BSD-3-Clause, ISC,
  0BSD, CC0 1.0, or public domain (not copyleft licenses such as GPL, LGPL, or
  AGPL).

Do not import or mirror privately licensed courses, textbooks, or curricula —
even with rewritten text — unless the rights holder has released that material
under one of the accepted licenses above. Private permission granted only to
Graphibou is not enough, because everything in `data/` is redistributed to
everyone under CC BY-SA 4.0. Whenever third-party material is used, record its
source, attribution, and a link to the license grant in the pull request — and,
for a node, in its `notes` field.
