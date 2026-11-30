# Graphibou

A map of elementary mathematical concepts, connected by "requires" edges: what
a student needs to know before a concept can be introduced to them.

The goal is to help students, with or without the help of an LLM, to:

- map what they know,
- identify their gaps,
- plan a path towards a concept or result they want to learn.

The graph is written in English and French.

Browse it at <https://barkibou.github.io/graphibou/>.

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
- **Notes do not count.** `notes` are editorial remarks and never create a
  dependency.
- **List only direct prerequisites.** If A requires B and B requires C, A does
  not list C.

## Adding a node

Create `data/nodes/<id>.yaml`. The file name is the node's id: lowercase English
words joined by hyphens, and it should never change once other nodes refer to
it.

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
requires:
  - id-of-a-prerequisite
```

`label`, `description`, `examples` and `requires` are mandatory, in both
languages. Use `requires: []` for a node with no prerequisite.

A French colon (with a space before it) inside a list item breaks the YAML
unless the whole item is quoted. The validator reports it.

### Topics

A node can be tagged with one or more topics, which group nodes for browsing
and for choosing what to learn. Topics never create a dependency. The allowed
topics and their labels are listed in `data/topics.yaml`; check that list
before adding a new one. A topic that no node uses is reported as an
error.

### Kinds

Most nodes introduce an idea, and have no `kind`. Two kinds mark nodes that
build on an idea introduced by another node:

- `notation`: a way of writing it, such as the sign + for addition.
- `strategy`: one way of carrying it out among others, such as adding by
  counting on.

A kind says what sort of node this is, where a topic says what it is about.
Like topics, kinds never create a dependency.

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

Check the graph (fields, languages, kinds, topics, unknown references, cycles,
redundant edges):

```
uv run graphibou validate
```

Build the viewer, a single HTML page showing the graph and the dependency
chain of any node:

```
uv run graphibou viewer
open build/index.html
```

Type-check the code:

```
uv run mypy
```

On GitHub, every pull request and every push to `main` is validated, and every
push to `main` also publishes the viewer (`.github/workflows/pages.yml`).

## Layout

```
data/nodes/      one YAML file per node
data/topics.yaml the list of topics
graphibou/       the Python tools
viewer/          the HTML, CSS and JavaScript of the viewer
```
