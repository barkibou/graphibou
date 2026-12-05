# Working on Graphibou with an AI agent

Instructions for AI agents (and the humans directing them). The rules of the
graph itself live in [README.md](README.md): what `requires` means, how nodes
are cut, YAML fields, topics, kinds, and flags. Read those sections first; this
file only adds operational rules and house conventions.

## Guardrails & ownership

- **Check state first**: the repo changes between sessions — run `git status`
  and `git log -n 5 --oneline` before editing.
- **Branch & PR workflow**: work on a branch (`main` is protected). Do not
  merge PRs or post on GitHub unless explicitly asked.
- **Agree on a new strand first**: a new area of mathematics or a new kind of
  node is a question of scope, which the maintainers settle. Ask the person
  directing you before writing it; if they are not a maintainer, the question
  goes in a GitHub issue first.
- **Flags are maintainers' calls**: apply the README rules, then list in your
  report every flag you set *and* every flag you considered and left off (with
  the reason) so a maintainer can reverse either easily.
- **Model provenance**: Graphibou aims to capture what strong models know about
  how mathematics is learned in a stable, reviewed graph. Cutting nodes and
  choosing minimal prerequisites rely on subtle judgment, so stronger models
  make a real difference; record the model used in a commit trailer
  (`Model: <model id>`) so any part of the graph can be revisited as models
  improve.
- **Independent review**: every batch passes the validator and is reviewed by a
  maintainer or a different model from the one that wrote it.

## Authoring a batch of nodes

Work in small batches on one subject, so that every node can be read closely
and the batch accepted or changed as a whole. In practice that has meant
about five nodes; a restructuring may touch more files.

1. **Read the files of the nodes your batch `requires`** before writing — do
   not guess what they cover or leave out from their ids alone.
2. **Write atomic nodes with minimal `requires`** — list only the direct
   prerequisites strictly needed to read `description` and `examples` (no
   loosely related nodes, no redundant transitive edges). When in doubt, split
   rather than bundle (see *Cutting nodes* in `README.md`). If the validator
   asks for a prerequisite edge because of a single example, first ask whether
   the example should change instead.
3. **Update `NOTATION_RULES`** in `graphibou/validate.py` if the batch adds a
   new `kind: notation` symbol that should be enforced across the graph.
4. **Fix stale notes** in existing nodes (search for *"not covered"*, *"left
   to"*, *"does not have"*, etc.) and update them in both languages.
5. **Run all checks** until clean:
   ```
   uv run graphibou validate
   uv run mypy
   ```
6. **Report**: a table of new nodes (`id`, `requires`, `kind`/`flags`), any
   borderline calls a maintainer may want to revisit, and a commit message
   (including `Model: <model id>`).

## Reviewing a batch

When reviewing another author's or model's batch, be critical rather than
polite (and if everything is clean, say so briefly without inventing nits):

- Run `uv run graphibou validate` (and `uv run mypy` if Python changed).
- Check atomicity (whether any node bundles two ideas that should be split) and
  verify all arithmetic and `en`/`fr` parity.
- Check `requires` minimality and transitive prerequisites against every
  example — catch missing prerequisites *and* edges that exist only because of
  one example (suggest changing the example instead).
- Challenge `leap` (does an *existing* concept change meaning, or is it a
  downstream symptom/application?), `milestone`, and `kind: strategy` (could a
  later node need to require it?).
- Check `notes` and `sources` against the rest of the graph: contradictions
  with earlier nodes, misconceptions placed in `examples` instead of `notes`,
  stale *"not covered"* notes in existing files, and `sources` that do not
  match the historical claim.

## Node style & conventions

- **Languages**: ids, code, and docs are in English. `label`, `description`,
  `examples`, `aliases`, and `notes` are in English and French; write natural
  French rather than translating word for word. `examples` must match 1-for-1
  across languages.
- **Spelling & formatting**:
  - American English with SI metric units (`meter`, `parentheses`, `percent`,
    `recognize`, `factor`); put British spellings and terms in `aliases`.
  - Decimals: `2.35` (EN) / `2,35` (FR). Percentages: `30%` (EN) / `30 %` (FR).
    Large numbers: space separator (`45 300`).
  - Unicode operators: `−` (U+2212), `×`, `÷`, `≤`, `≥`, `√`, `…`, `°` — never
    ASCII `-` or `x` between numbers. Quote YAML list items containing `: `.
- **Conventions**:
  - `a × b` means *a* groups of *b* (number of times first).
  - Idea nodes use no written signs, and no digits where words suffice; signs
    belong in their `kind: notation` node.
  - In algebra, use `n` until `several-letters`; afterwards, pick letters that
    recall the quantity (they may differ between EN and FR, e.g. `l`/`w` vs
    `L`/`l`).
  - Avoid money contexts (currencies vary by country).
- **Notes & sources**:
  - Put learner misconceptions in `notes` (*"The common mistake is…"*), never
    in `description` or `examples`.
  - Refer to other nodes by their exact `id` in both languages (checked by the
    validator).
  - When a node could look like a `leap` and is left unflagged, explain why in
    `notes` and name where the change is made (*"Not flagged as a leap…"*).
  - History belongs only in `notes`, and every factual claim needs a `sources`
    entry (`title` + `https://` `url`). No nodes about math history or culture.

## Code & viewer

- Python is strictly type-annotated and must pass `uv run mypy`.
- Keep functions pure: build and return new values instead of mutating
  arguments (no `errors += ...` on a passed-in list).
- The viewer (`viewer/`) is plain HTML, CSS, and JS with no build step. Check
  changes with `node --check viewer/viewer.js`, rebuild via
  `uv run graphibou viewer`, and verify in a browser — not only by reading.
