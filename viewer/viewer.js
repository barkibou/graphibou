const { nodes: NODES, topics: TOPICS } = "__GRAPH_DATA__";

const TEXT = {
  en: {
    legendBefore: "Needed first", legendAfter: "Builds on it",
    hint: "Select a concept to see what it requires and what builds on it.",
    aliases: "Also called", kind: "Kind", topics: "Topics", examples: "Examples", notes: "Editorial notes",
    requires: "Requires directly", requiredBy: "Directly required by",
    allBefore: "Everything needed first", none: "Nothing",
    kinds: { notation: "Notation", strategy: "Strategy" },
  },
  fr: {
    legendBefore: "À connaître avant", legendAfter: "S'appuie dessus",
    hint: "Sélectionnez une notion pour voir ce qu'elle requiert et ce qui s'appuie dessus.",
    aliases: "Aussi appelé", kind: "Nature", topics: "Thèmes", examples: "Exemples", notes: "Notes éditoriales",
    requires: "Requiert directement", requiredBy: "Directement requis par",
    allBefore: "Tout ce qu'il faut connaître avant", none: "Rien",
    kinds: { notation: "Notation", strategy: "Stratégie" },
  },
};

const NODE_W = 190, NODE_H = 58, GAP_X = 28, GAP_Y = 64;

let lang = (navigator.language || "").toLowerCase().startsWith("en") ? "en" : "fr";
let selected = null;
// The graph as seen in the current language (see buildView).
let ids = [], requires = {}, requiredBy = {};

// Everything reachable from `start` by following `next` (not including start).
function reach(start, next) {
  const seen = new Set(), stack = [...next(start)];
  while (stack.length) {
    const id = stack.pop();
    if (seen.has(id)) continue;
    seen.add(id);
    stack.push(...next(id));
  }
  return seen;
}
const ancestors = (id) => reach(id, (n) => requires[n]);
const descendants = (id) => reach(id, (n) => requiredBy[n]);

// A node only exists in the languages its label is written in. In the other
// languages it is skipped, and whatever required it requires its prerequisites
// instead.
function buildView() {
  ids = Object.keys(NODES).filter((id) => lang in NODES[id].label);
  const visible = new Set(ids), memo = {};
  const effective = (id, trail) => {
    if (memo[id]) return memo[id];
    const out = new Set();
    if (trail.has(id)) return out; // cycle; the validator reports it
    trail.add(id);
    for (const req of NODES[id].requires) {
      if (!(req in NODES)) continue;
      if (visible.has(req)) out.add(req);
      else for (const passed of effective(req, trail)) out.add(passed);
    }
    return (memo[id] = out);
  };
  requires = Object.fromEntries(ids.map((id) => [id, [...effective(id, new Set())]]));
  // Skipping nodes can leave an edge that is already implied by another one.
  for (const id of ids) {
    const list = requires[id];
    requires[id] = list.filter((req) => !list.some((other) => other !== req && ancestors(other).has(req)));
  }
  requiredBy = Object.fromEntries(ids.map((id) => [id, []]));
  for (const id of ids) for (const req of requires[id]) requiredBy[req].push(id);
}

// Layered layout: a node sits one row below its deepest prerequisite, and rows
// are ordered to keep each node near the average position of its neighbours.
function layout() {
  const depth = {};
  const depthOf = (id) => {
    if (!(id in depth)) {
      depth[id] = 0; // guards against cycles
      depth[id] = requires[id].length ? 1 + Math.max(...requires[id].map(depthOf)) : 0;
    }
    return depth[id];
  };
  const rows = [];
  for (const id of ids) (rows[depthOf(id)] ??= []).push(id);

  const slot = {};
  const place = () => rows.forEach((row) => row.forEach((id, i) => { slot[id] = (i + 0.5) / row.length; }));
  const mean = (list, fallback) => list.length ? list.reduce((s, n) => s + slot[n], 0) / list.length : fallback;
  place();
  for (let sweep = 0; sweep < 6; sweep++) {
    const down = sweep % 2 === 0;
    const order = down ? rows.slice(1) : rows.slice(0, -1).reverse();
    for (const row of order) {
      const key = Object.fromEntries(row.map((id) => [id, mean(down ? requires[id] : requiredBy[id], slot[id])]));
      row.sort((a, b) => key[a] - key[b]);
      place();
    }
  }

  const widest = Math.max(...rows.map((row) => row.length));
  const width = widest * NODE_W + (widest - 1) * GAP_X;
  const pos = {};
  rows.forEach((row, r) => {
    const rowWidth = row.length * NODE_W + (row.length - 1) * GAP_X;
    row.forEach((id, i) => {
      pos[id] = { x: (width - rowWidth) / 2 + i * (NODE_W + GAP_X), y: r * (NODE_H + GAP_Y) };
    });
  });
  return { pos, width, height: rows.length * NODE_H + (rows.length - 1) * GAP_Y };
}

const canvas = document.getElementById("canvas");
const svg = canvas.querySelector("svg");
const panel = document.getElementById("panel");
let nodeEls = {}, edgeEls = [];

function el(tag, props = {}, children = []) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

function draw() {
  Object.values(nodeEls).forEach((button) => button.remove());
  svg.replaceChildren();
  nodeEls = {};
  edgeEls = [];
  const { pos, width, height } = layout();
  canvas.style.width = width + "px";
  canvas.style.height = height + "px";
  svg.setAttribute("width", width);
  svg.setAttribute("height", height);
  for (const id of ids) {
    for (const req of requires[id]) {
      const x1 = pos[req].x + NODE_W / 2, y1 = pos[req].y + NODE_H;
      const x2 = pos[id].x + NODE_W / 2, y2 = pos[id].y;
      const bend = (y2 - y1) / 2;
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      path.setAttribute("d", `M${x1},${y1} C${x1},${y1 + bend} ${x2},${y2 - bend} ${x2},${y2}`);
      path.setAttribute("class", "edge");
      svg.append(path);
      edgeEls.push({ path, from: req, to: id });
    }
    const button = el("button", { type: "button", className: "node" });
    Object.assign(button.style, {
      left: pos[id].x + "px", top: pos[id].y + "px", width: NODE_W + "px", height: NODE_H + "px",
    });
    button.addEventListener("click", (event) => { event.stopPropagation(); select(id); });
    canvas.append(button);
    nodeEls[id] = button;
  }
}

function linkList(list, cls) {
  const t = TEXT[lang];
  if (!list.length) return el("p", { className: "empty", textContent: t.none });
  return el("div", { className: "links " + cls }, list.map((id) => {
    const button = el("button", { type: "button", textContent: NODES[id].label[lang] });
    button.addEventListener("click", () => select(id));
    return button;
  }));
}

function render() {
  const t = TEXT[lang];
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-t]").forEach((n) => { n.textContent = t[n.dataset.t]; });
  document.querySelectorAll(".lang button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.lang === lang));

  const before = selected ? ancestors(selected) : new Set();
  const after = selected ? descendants(selected) : new Set();
  const state = (id) => id === selected ? "selected" : before.has(id) ? "before" : after.has(id) ? "after" : selected ? "dim" : "";
  for (const id of ids) {
    nodeEls[id].textContent = NODES[id].label[lang];
    nodeEls[id].className = "node " + state(id);
  }
  for (const { path, from, to } of edgeEls) {
    const onBefore = (to === selected || before.has(to)) && before.has(from);
    const onAfter = (from === selected || after.has(from)) && after.has(to);
    path.setAttribute("class", "edge " + (onBefore ? "before" : onAfter ? "after" : selected ? "dim" : ""));
  }

  panel.replaceChildren();
  if (!selected) {
    panel.append(el("p", { className: "empty", textContent: t.hint }));
    return;
  }
  const node = NODES[selected];
  const direct = requires[selected];
  const indirect = [...before].filter((id) => !direct.includes(id));
  panel.append(
    el("h2", { textContent: node.label[lang] }),
    el("div", { className: "id", textContent: selected }),
  );
  const sep = lang === "fr" ? " : " : ": ";
  const aliases = node.aliases?.[lang];
  if (aliases?.length) panel.append(el("p", { className: "aliases", textContent: t.aliases + sep + aliases.join(", ") }));
  if (node.kind) panel.append(el("p", { className: "aliases", textContent: t.kind + sep + (t.kinds[node.kind] ?? node.kind) }));
  const topics = (node.topics ?? []).map((topic) => TOPICS[topic]?.[lang] ?? topic);
  if (topics.length) panel.append(el("p", { className: "aliases", textContent: t.topics + sep + topics.join(", ") }));
  panel.append(
    el("p", { textContent: node.description[lang], style: "margin-top: 12px" }),
    el("h3", { textContent: t.examples }),
    el("ul", {}, node.examples[lang].map((example) => el("li", { textContent: example }))),
    el("h3", { textContent: t.requires }), linkList(direct, "before"),
  );
  if (indirect.length) panel.append(el("h3", { textContent: t.allBefore }), linkList([...direct, ...indirect], "before"));
  panel.append(el("h3", { textContent: t.requiredBy }), linkList(requiredBy[selected], "after"));
  const notes = node.notes?.[lang];
  if (notes?.length) panel.append(
    el("h3", { textContent: t.notes }),
    el("ul", { className: "notes" }, notes.map((note) => el("li", { textContent: note }))),
  );
}

function select(id) {
  selected = id;
  render();
  if (id) nodeEls[id].scrollIntoView({ block: "nearest", inline: "nearest" });
}

document.querySelectorAll(".lang button").forEach((b) => b.addEventListener("click", () => {
  lang = b.dataset.lang;
  if (selected && !(lang in NODES[selected].label)) selected = null;
  buildView();
  draw();
  render();
}));
document.getElementById("scroll").addEventListener("click", () => select(null));
document.addEventListener("keydown", (event) => { if (event.key === "Escape") select(null); });

buildView();
draw();
render();
if (ids.includes(location.hash.slice(1))) select(location.hash.slice(1));
