---
title: Knowledge Spaces and Learning Spaces
authors: Jean-Paul Doignon, Jean-Claude Falmagne
year: 2015
url: https://arxiv.org/pdf/1511.06757
sha256: 6a504095b40f3c612bf0ba19e86a55d10e5185e34b612fc4ec9bec609e1d4ae1
license: not stated in the document; the terms of arXiv were not checked
---

A survey of knowledge space theory, 51 pages. Pages are those of the PDF,
which are also the printed ones.

## What it says that we use

- **The words of the theory** (p. 3, Definition 1). The items are what can
  be known, here the nodes. A knowledge state, or state, is a set of items
  that one learner can know at some moment. The items with the collection
  of all their states are a knowledge structure.
- **A knowledge space** (p. 8, Definition 5) is a collection of states
  closed under union: when two sets of items are states, the items that are
  in one or the other are a state too.
- **One list of prerequisites per item gives states closed under union and
  under intersection** (p. 10, Theorem 10, which the survey credits to
  Birkhoff, 1937). A relation "q comes before r" that holds of each item
  with itself and passes along chains is a quasi order: `requires`, followed
  as far down as it goes, is one. The theorem says that such a relation and
  a collection of states closed under union and under intersection, which
  the survey calls a quasi ordinal space, are the same information. The
  states are the sets that hold, with each item, all that comes before it.
  This is the case of a graph where each node has one list of `requires`.
- **Closure under intersection is the part that fails with alternatives**
  (p. 10): it "does not make good pedagogical sense". The survey gives no
  reason there. Ours: when an item can be reached in two ways, two learners
  may both know it, and what they have in common may lack both ways.
- **Several ways to an item are written as clauses** (p. 14, Definition 17).
  A clause for an item is a set of items that is enough to know it, the item
  itself included. A surmise function gives each item its clauses, at least
  one, under three conditions: a clause holds its item; a clause holds, for
  each of its items, a clause for that item; and no clause of an item is
  inside another clause of the same item.
- **An item with three clauses** (pp. 13–14, Example 16). Among five items
  a to e, item b has the clauses {b, d}, {a, b, c} and {b, c, e}: b is
  mastered after "either item d, or items a and c, or items c and e". This
  is the shape of an item that has alternative sets of prerequisites.
- **Clauses and knowledge spaces say the same thing** (p. 14, Theorem 18,
  which the survey credits to Doignon and Falmagne, 1985). The clauses of an
  item are the smallest states that hold it, which the survey calls the
  atoms at that item (p. 11, Definition 12). The theorem says that giving
  the clauses of every item and giving the states are the same information,
  for a knowledge space where every state that holds an item holds an atom
  at it (a granular one). Every finite knowledge space is such (p. 11).
- **A learning space** (p. 5, Definition 3) is a collection of states with
  two properties: from a state inside a larger one, the larger is reached
  one item at a time, and an item that can be learned from a state can be
  learned from any larger state. A finite knowledge space is a learning
  space exactly when no clause is a clause for two items (p. 15, Theorem 19).

## What it does not say

- **No reduced diagram for clauses.** The Hasse diagram, which draws an
  order with only the edges that no chain of other edges gives, is named for
  orders only. For items with clauses the survey says that attempts to
  extend it "are reported" in two other works, Doignon and Falmagne (1999)
  and Falmagne and Doignon (2011), and gives none (p. 15). Read: pp. 10–15.
  Sections 6 to 12 were searched for "Hasse", "diagram" and "clause" only.
- **Nothing on mathematics curricula** as such, or on what makes a good item.

## Used in

- discussion #38, for what alternative sets of prerequisites would mean for
  the graph and for a check of redundant edges.
