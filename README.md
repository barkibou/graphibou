# Graphibou

A map of mathematical concepts, connected by "requires" edges: what a student
needs to know before a concept can be introduced to them.

It starts at counting and currently reaches first equations and formulas,
through the four operations, fractions, decimals, negative numbers,
proportionality and powers, with the shapes, areas and volumes that the numbers
call for.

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
- **Choose a topic** in the menu to draw the concepts of that topic alone.
- **Press Milestones** to draw the milestones alone, of the whole graph or of
  the chosen topic.
- **Zoom** with the buttons, or with Ctrl or Cmd and the mouse wheel.

In a view that leaves concepts out, a link may pass through concepts that are
not drawn. Requiring is transitive, so it is still a true link.

The address records the view, so that it can be shared: `?topic=fractions` for
a topic, `?view=milestones` for the milestones, both joined by `&`, and
`#equal-fractions` for the selected concept. The focus is not recorded.

## What "requires" means

Each node carries a short introduction: its `description` and its `examples`.

> **A requires B if the introduction of A cannot be read without B.**

This is about familiarity, not about logical foundations. Students meet
objects and procedures long before their rigorous definitions or proofs, so
this graph differs from a formal dependency graph such as mathlib's.

Rules that follow from it:

- **Introduce a concept the way a learner first meets it**, which is usually
  the way that needs the fewest prerequisites. The exponential function is
  introduced as extending repeated multiplication, not as a power series.
- **Richer characterizations are separate nodes.** "The exponential equals its
  power series" requires both the exponential and power series.
- **Rigor is a separate node too.** The ε–N definition of a limit requires the
  intuitive notion of a limit, not the other way round.
- **Examples count.** If an example uses fractions, the node requires
  fractions. Keep to the few examples needed to make the concept workable.
- **A written method requires the facts its examples use as known.** When an
  example states `7 + 8 = 15` or `3 × 3 = 9` and moves on without working it
  out, the node requires the corresponding facts node.
- **Notes do not count.** `notes` are editorial remarks and never create a
  dependency.
- **The graph is a connected DAG.** There are no cycles (a concept cannot
  require itself, directly or indirectly), and all nodes form a single
  component — new strands must connect naturally without artificial edges.
- **List only direct prerequisites.** Requiring is transitive: if A requires B
  and B requires C, A already requires C and does not list it.
- **Everyday words create an edge only when they carry the idea.** "The next
  number is the one said right after it" relies on *after*, so it requires
  `before-and-after`. "Pointing at the apples, then answering" does not.

## Cutting nodes

Each node holds one atomic idea. When in doubt, split: if a node can be
divided into two things that can be learned, practiced or required
separately, it should be two nodes. (Repetitive instances of the same idea,
such as one node per power of ten, are not split.) These rules say where one
node ends and the next begins.

- **Split two ideas that are learned at different times.** Counting a
  collection that is already there and taking five objects out of a box are
  two nodes (`counting-objects`, `making-a-collection`), because the first is
  mastered well before the second.
- **Separate an idea from the ways of writing it and of carrying it out.**
  `addition` is what adding means, `addition-notation` is the sign +, and
  `addition-by-counting-on` is one way of finding a sum. Where an idea can be
  held without writing, its node uses no written signs: `grouping-in-tens`
  speaks of bundles of ten, and `two-digit-numbers` writes them.
- **A boundary case must not set the prerequisites of a whole node.** Counting
  backwards stops at one, so `counting-backwards` does not require `zero`.
  Going on to zero is its own node, `zero-in-counting-sequence`.
- **An example must not bring in a prerequisite the idea does not need.**
  If "the third bead starting from the left" is the only reason a node
  requires `left-and-right`, change the example.
- **No umbrella nodes.** There is no node for "addition in general" that
  gathers the others. Grouping is done by topics.
- **A thin node is fine, an artificial edge is not.** `equals-sign` says
  little on its own, but without it writing subtractions would require
  writing additions, only to get the sign =.
- **Say why in the notes.** When a node is cut in a way that is not obvious,
  a note gives the reason.

## Adding a node

Create `data/nodes/<id>.yaml`. The file name is the node's id: lowercase English
words joined by hyphens, and it should never change once other nodes refer to
it. The plain id names the idea itself (`addition`), and longer ids name what
is built on it (`addition-notation`, `addition-by-counting-on`).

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
    The introduction: what the concept is, in the words a learner first
    meets it with.
  fr: >
    L'introduction : ce qu'est la notion, dans les mots avec lesquels un
    élève la rencontre pour la première fois.
examples:
  en:
    - A first worked example.
  fr:
    - Un premier exemple traité.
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

A French colon (with a space before it) inside a list item breaks the YAML
unless the whole item is quoted. The validator reports it.

`sources` is for claims of fact that come from outside mathematics, such as a
date or a name in a historical note. A reader cannot check those from the node
itself, so the node says where they come from. The mathematics needs no source.
A source has a `title` and an `https` address, and is the same for both
languages.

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
  separate paths that make it.
- `fluency`: a node that must become quick and sure, where the answer comes at
  once without being worked out, such as the times tables. Understanding it
  is not enough, because later written methods use it as a step. Counting
  sequences do not carry it, since reciting them smoothly is already what
  those nodes are.

Flags do not depend on any school programme: what is expected at the end of a
given year is a different question. Like topics and kinds, they never create a
dependency.

### Nodes that exist in one language only

A few nodes only make sense in one language, such as counting up to
soixante-neuf before the irregular French numbers. Write them in that language
only and declare them in `LANGUAGE_SPECIFIC` in `graphibou/validate.py`, with
a comment giving the reason. In the other language the node is skipped, and
whatever required it requires its prerequisites instead.

## Tools

The tools are a small Python package, `graphibou`, run with
[uv](https://docs.astral.sh/uv/), which installs what is needed on the first
run.

Check the graph (fields, languages, kinds, topics, flags, sources, duplicate labels,
examples that match across languages, operator typography, unknown references,
cycles, redundant edges, disconnected components, the strategy rule, notes that name a
node which does not exist, and written notation prerequisites):

```
uv run graphibou validate
```

Build the viewer, a single HTML page described in "Browsing the graph" above:

```
uv run graphibou viewer
open build/index.html
```

Type-check the code:

```
uv run mypy
```

On GitHub, every pull request and every push to `main` is validated and
type-checked, and every
push to `main` also publishes the viewer (`.github/workflows/pages.yml`).

## Layout

```
data/nodes/      one YAML file per node
data/topics.yaml the list of topics
graphibou/       the Python tools
viewer/          the HTML, CSS and JavaScript of the viewer
```
