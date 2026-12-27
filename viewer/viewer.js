const { nodes: NODES, topics: TOPICS, gathering } = "__GRAPH_DATA__";
// Nodes that gather a whole progression: every step they require is drawn,
// even when a step already leads to another.
const GATHERING = new Set(gathering);

const TEXT = {
  en: {
    legendBefore: "Needed first", legendAfter: "Builds on it", legendStrategy: "Strategy",
    legendMilestone: "Milestone", legendLeap: "Conceptual leap", legendFluency: "Fluency",
    hint: "Select a concept to see what it requires and what builds on it. Double-click it to show only those.",
    aliases: "Also called", kind: "Kind", flags: "Flags", topics: "Topics", examples: "Examples", nonExamples: "Non-examples", notes: "Editorial notes", sources: "Sources",
    requires: "Requires directly", requiredBy: "Directly required by",
    exampleRequires: "This example also needs",
    nonExampleRequires: "This non-example also needs",
    legendExamples: "Needed by examples only",
    ideas: "Without examples", ideasTitle: "Leave out what only the examples need (the dashed links)", ideasLeave: "Show again what the examples need",
    allBefore: "Everything needed first", none: "Nothing",
    buildOn: (n) => n === 1 ? "1 concept builds on this" : n + " concepts build on this",
    kinds: { notation: "Notation", strategy: "Strategy" },
    flagNames: { milestone: "Milestone", leap: "Conceptual leap", fluency: "Fluency" },
    search: "Search a concept", noMatch: "No concept found",
    zoomOut: "Zoom out", zoomIn: "Zoom in", zoomFit: "Fit", zoomFull: "100%", zoomGroup: "Zoom",
    focus: "Focus", focusTitle: "Show only the selected concept, what it requires and what builds on it (or double-click a concept)",
    focusLeave: "Back to the whole graph", focusLeaveToTopic: "Back to the topic", focusLeaveToMilestones: "Back to the milestones",
    topic: "Topic", allTopics: "All topics",
    milestones: "Milestones", milestonesTitle: "Show only the milestones", milestonesLeave: "Show the other concepts again",
    milestonesHint: (n) => `Showing the ${n} milestones. A link may pass through concepts that are not drawn.`,
    topicMilestonesHint: (name, n) => n === 0 ? `The topic “${name}” has no milestone.`
      : n === 1 ? `Showing the only milestone of the topic “${name}”.`
      : `Showing the ${n} milestones of the topic “${name}”. A link may pass through concepts that are not drawn.`,
    topicHint: (name, n) => `Showing the ${n} concepts of the topic “${name}”. A link may pass through concepts of other topics, which are not drawn.`,
  },
  fr: {
    legendBefore: "À connaître avant", legendAfter: "S'appuie dessus", legendStrategy: "Stratégie",
    legendMilestone: "Étape clé", legendLeap: "Saut conceptuel", legendFluency: "Automatisme",
    hint: "Sélectionnez une notion pour voir ce qu'elle requiert et ce qui s'appuie dessus. Double-cliquez dessus pour n'afficher que celles-là.",
    aliases: "Aussi appelé", kind: "Nature", flags: "Repères", topics: "Thèmes", examples: "Exemples", nonExamples: "Non-exemples", notes: "Notes éditoriales", sources: "Sources",
    requires: "Requiert directement", requiredBy: "Directement requis par",
    exampleRequires: "Cet exemple demande aussi",
    nonExampleRequires: "Ce non-exemple demande aussi",
    legendExamples: "Requis par des exemples seulement",
    ideas: "Sans les exemples", ideasTitle: "Retirer ce que seuls les exemples demandent (les liens en pointillés)", ideasLeave: "Afficher de nouveau ce que les exemples demandent",
    allBefore: "Tout ce qu'il faut connaître avant", none: "Rien",
    buildOn: (n) => n === 1 ? "1 notion s'appuie dessus" : n + " notions s'appuient dessus",
    kinds: { notation: "Notation", strategy: "Stratégie" },
    flagNames: { milestone: "Étape clé", leap: "Saut conceptuel", fluency: "Automatisme" },
    search: "Chercher une notion", noMatch: "Aucune notion trouvée",
    zoomOut: "Dézoomer", zoomIn: "Zoomer", zoomFit: "Tout voir", zoomFull: "100 %", zoomGroup: "Zoom",
    focus: "Vue ciblée", focusTitle: "N'afficher que la notion sélectionnée, ce qu'elle requiert et ce qui s'appuie dessus (ou double-cliquer sur une notion)",
    focusLeave: "Revenir au graphe entier", focusLeaveToTopic: "Revenir au thème", focusLeaveToMilestones: "Revenir aux étapes clés",
    topic: "Thème", allTopics: "Tous les thèmes",
    milestones: "Étapes clés", milestonesTitle: "N'afficher que les étapes clés", milestonesLeave: "Afficher de nouveau les autres notions",
    milestonesHint: (n) => `Affichage des ${n} étapes clés. Un lien peut passer par des notions qui ne sont pas dessinées.`,
    topicMilestonesHint: (name, n) => n === 0 ? `Le thème « ${name} » n'a pas d'étape clé.`
      : n === 1 ? `Affichage de la seule étape clé du thème « ${name} ».`
      : `Affichage des ${n} étapes clés du thème « ${name} ». Un lien peut passer par des notions qui ne sont pas dessinées.`,
    topicHint: (name, n) => `Affichage des ${n} notions du thème « ${name} ». Un lien peut passer par des notions d'autres thèmes, qui ne sont pas dessinées.`,
  },
};

// Two edges that run side by side need less room between them than two nodes.
const NODE_W = 160, NODE_H = 86, GAP_X = 24, GAP_Y = 64, GAP_EDGES = 12;

let lang = (navigator.language || "").toLowerCase().startsWith("en") ? "en" : "fr";
let selected = null;
// The node the drawing is focused on, if any: only that node, what it requires
// and what builds on it are then drawn. Only the Focus button and a double
// click set it, so that selecting nodes never moves them.
let focused = null;
// Two filters limit the drawing, and can be used together: a topic, and the
// milestones alone. The focus, when there is one, is drawn in their place, and
// leaving the focus comes back to them.
let topic = null;
let milestonesOnly = false;
// Whether the graph leaves out what only examples require. It is then the
// graph of the ideas alone, and otherwise the graph of what is learned first.
let ideasOnly = false;
// The graph as seen in the current language (see buildView). `byExamples`
// holds, for each node, those of its links that only its examples require.
let ids = [], requires = {}, requiredBy = {}, byExamples = {};
// An idea that a node lists beside the notation that writes it: the link is
// not drawn, since the notation implies it, but the panel names it.
let beside = {}, besideBy = {};
// Everything below a node in the graph of the ideas, whichever graph is drawn.
let belowAsIdea = () => new Set();
// The part of it that is drawn (see shownGraph).
let shown = [], shownRequires = {};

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

// The examples of a node, then its non-examples: the cases that fit the idea, then those that do not.
const casesOf = (node) => [...node.examples, ...(node["non-examples"] ?? [])];
// What the examples and the non-examples of a node require on top of the node.
const exampleRequires = (id) => casesOf(NODES[id]).flatMap((example) => example.requires ?? []);

// Whether a notation node writes an idea: it requires it directly, and the
// idea is not a notation itself (the validator has the same test).
const writes = (notation, idea) =>
  NODES[notation].kind === "notation" && NODES[idea].kind !== "notation" && NODES[notation].requires.includes(idea);

// A node only exists in the languages its label is written in. In the other
// languages it is skipped, and whatever required it requires its prerequisites
// instead.
function buildView() {
  ids = Object.keys(NODES).filter((id) => lang in NODES[id].label);
  const visible = new Set(ids);
  // The links between the nodes of this language, each node starting from `own`.
  const linksFrom = (own) => {
    const memo = {};
    const effective = (id, trail) => {
      if (memo[id]) return memo[id];
      const out = new Set();
      if (trail.has(id)) return out; // cycle; the validator reports it
      trail.add(id);
      for (const req of own(id)) {
        if (!(req in NODES)) continue;
        if (visible.has(req)) out.add(req);
        else for (const passed of effective(req, trail)) out.add(passed);
      }
      return (memo[id] = out);
    };
    return Object.fromEntries(ids.map((id) => [id, [...effective(id, new Set())]]));
  };
  const belowIn = (graph) => {
    const memo = {};
    return (id) => (memo[id] ??= reach(id, (n) => graph[n]));
  };
  // Skipping nodes can leave a link that is already implied by another one.
  const ideas = linksFrom((id) => NODES[id].requires);
  const belowIdeas = belowIn(ideas);
  belowAsIdea = belowIdeas;
  requires = {};
  byExamples = {};
  for (const id of ids) {
    const list = ideas[id];
    const implying = (req) => list.filter((other) => other !== req && belowIdeas(other).has(req));
    requires[id] = list.filter((req) => GATHERING.has(id) || !implying(req).length);
    beside[id] = NODES[id].requires.filter((req) => list.includes(req) && implying(req).length && implying(req).every((other) => writes(other, req)));
    byExamples[id] = new Set();
  }
  if (!ideasOnly) {
    // A link that an example requires is added unless another link implies it.
    const all = linksFrom((id) => [...NODES[id].requires, ...exampleRequires(id)]);
    const belowAll = belowIn(all);
    for (const id of ids) {
      const list = all[id];
      const added = list.filter((req) => !ideas[id].includes(req) && !list.some((other) => other !== req && belowAll(other).has(req)));
      requires[id] = [...requires[id], ...added];
      byExamples[id] = new Set(added);
    }
  }
  requiredBy = Object.fromEntries(ids.map((id) => [id, []]));
  for (const id of ids) for (const req of requires[id]) requiredBy[req].push(id);
  besideBy = Object.fromEntries(ids.map((id) => [id, []]));
  for (const id of ids) for (const req of beside[id]) besideBy[req].push(id);
}

const inTopic = (id) => !topic || (NODES[id].topics ?? []).includes(topic);
const isMilestone = (id) => (NODES[id].flags ?? []).includes("milestone");
const filtered = () => topic !== null || milestonesOnly;
// Whether the filters let a node through.
const kept = (id) => inTopic(id) && (!milestonesOnly || isMilestone(id));

// The nodes that the filters keep, alone. A node is linked to the nearest kept
// nodes that it needs, directly or through nodes that are not kept: requiring
// is transitive, so both are true links between the nodes that are drawn.
function filteredGraph() {
  const list = ids.filter(kept), memo = {};
  // The nearest kept nodes found by going up from a node.
  const nearest = (id) => {
    if (memo[id]) return memo[id];
    const out = new Set();
    for (const req of requires[id]) {
      if (kept(req)) out.add(req);
      else for (const passed of nearest(req)) out.add(passed);
    }
    return (memo[id] = out);
  };
  const links = {};
  for (const id of list) {
    const found = [...nearest(id)];
    links[id] = found.filter((req) => !found.some((other) => other !== req && ancestors(other).has(req)));
  }
  return { list, links };
}

// The nodes to draw, and for each the nodes it requires among them: the
// focused node with everything before and after it, the nodes that the filters keep, or
// the whole graph.
function shownGraph() {
  if (focused) {
    const family = new Set([focused, ...ancestors(focused), ...descendants(focused)]);
    const list = ids.filter((id) => family.has(id));
    const links = Object.fromEntries(list.map((id) => [id, requires[id].filter((req) => family.has(req))]));
    return { list, links };
  }
  if (filtered()) return filteredGraph();
  return { list: ids, links: requires };
}

// Layered layout. A node sits one row below its deepest prerequisite. An edge
// that spans several rows gets an invisible waypoint in each row it crosses,
// so that it is given room between the nodes instead of passing behind them.
// Rows are then ordered to reduce crossings, and nodes and waypoints are placed
// as close as possible to the ones they are linked to.
function layout(list, links) {
  // Filters can leave nothing to draw.
  if (!list.length) return { pos: {}, routes: {}, width: 0, height: 0 };
  const depth = {};
  const depthOf = (id) => {
    if (!(id in depth)) {
      depth[id] = 0; // guards against cycles
      depth[id] = links[id].length ? 1 + Math.max(...links[id].map(depthOf)) : 0;
    }
    return depth[id];
  };

  // Items are nodes (with an id and a width) and waypoints (no id, no width).
  const rows = [], item = {}, routes = {};
  for (const id of list) {
    item[id] = { id, w: NODE_W, up: [], down: [] };
    (rows[depthOf(id)] ??= []).push(item[id]);
  }
  for (const id of list) {
    for (const req of links[id]) {
      const via = [];
      let prev = item[req];
      for (let d = depth[req] + 1; d < depth[id]; d++) {
        const waypoint = { w: 0, up: [prev], down: [] };
        prev.down.push(waypoint);
        rows[d].push(waypoint);
        via.push(waypoint);
        prev = waypoint;
      }
      prev.down.push(item[id]);
      item[id].up.push(prev);
      routes[req + " " + id] = via;
    }
  }

  // Order each row by the average rank of its neighbors in the row above,
  // then below, and keep the ordering with the fewest crossings.
  const rank = () => rows.forEach((row) => row.forEach((it, i) => { it.rank = i; }));
  const crossings = () => {
    let count = 0;
    for (const row of rows) {
      const pairs = row.flatMap((it) => it.up.map((above) => [above.rank, it.rank]));
      for (let i = 0; i < pairs.length; i++) {
        for (let j = i + 1; j < pairs.length; j++) {
          if ((pairs[i][0] - pairs[j][0]) * (pairs[i][1] - pairs[j][1]) < 0) count++;
        }
      }
    }
    return count;
  };
  const average = (values) => values.reduce((sum, v) => sum + v, 0) / values.length;
  rank();
  let best = rows.map((row) => [...row]), fewest = crossings();
  for (let sweep = 0; sweep < 24 && fewest > 0; sweep++) {
    const down = sweep % 2 === 0;
    for (const row of down ? rows.slice(1) : rows.slice(0, -1).reverse()) {
      const key = new Map(row.map((it) => {
        const linked = down ? it.up : it.down;
        return [it, linked.length ? average(linked.map((other) => other.rank)) : it.rank];
      }));
      row.sort((a, b) => key.get(a) - key.get(b));
      row.forEach((it, i) => { it.rank = i; });
    }
    const count = crossings();
    if (count < fewest) { fewest = count; best = rows.map((row) => [...row]); }
  }
  best.forEach((row, r) => { rows[r] = row; });

  // Horizontal positions (x is the center of an item). `fit` moves the items
  // of a row as close as possible to where they want to be, without changing
  // their order or letting them overlap.
  const apart = (a, b) => (a.w + b.w) / 2 + (a.w || b.w ? GAP_X : GAP_EDGES);
  const fit = (row, wanted) => {
    const blocks = [];
    let offset = 0;
    row.forEach((it, i) => {
      if (i) offset += apart(row[i - 1], it);
      it.offset = offset;
      const { x, weight } = wanted(it);
      blocks.push({ sum: (x - offset) * weight, weight, count: 1 });
      while (blocks.length > 1 && blocks.at(-2).sum / blocks.at(-2).weight > blocks.at(-1).sum / blocks.at(-1).weight) {
        const last = blocks.pop(), block = blocks.at(-1);
        block.sum += last.sum;
        block.weight += last.weight;
        block.count += last.count;
      }
    });
    let i = 0;
    for (const block of blocks) {
      for (let k = 0; k < block.count; k++, i++) row[i].x = block.sum / block.weight + row[i].offset;
    }
  };
  // Waypoints pull harder than nodes, which keeps long edges straight.
  const towards = (linkedOf) => (it) => {
    const linked = linkedOf(it);
    if (!linked.length) return { x: it.x, weight: 0.01 };
    return { x: average(linked.map((other) => other.x)), weight: it.w ? 1 : 4 };
  };
  for (const row of rows) fit(row, () => ({ x: 0, weight: 1 }));
  for (let round = 0; round < 8; round++) {
    for (const row of rows.slice(1)) fit(row, towards((it) => it.up));
    for (const row of rows.slice(0, -1).reverse()) fit(row, towards((it) => it.down));
  }
  for (let round = 0; round < 8; round++) {
    for (const row of rows) fit(row, towards((it) => [...it.up, ...it.down]));
  }

  const all = rows.flat();
  const left = Math.min(...all.map((it) => it.x - it.w / 2));
  const pos = {};
  rows.forEach((row, r) => {
    for (const it of row) {
      it.x -= left;
      it.y = r * (NODE_H + GAP_Y);
      if (it.id) pos[it.id] = { x: it.x - NODE_W / 2, y: it.y };
    }
  });
  return {
    pos, routes,
    width: Math.max(...all.map((it) => it.x + it.w / 2)),
    height: rows.length * NODE_H + (rows.length - 1) * GAP_Y,
  };
}

const canvas = document.getElementById("canvas");
const svg = canvas.querySelector("svg");
const panel = document.getElementById("panel");
let nodeEls = {}, edgeEls = [], size = { width: 0, height: 0 };

function el(tag, props = {}, children = []) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

// A note names another node by its id between backticks. The id becomes a
// link to that node when the node is shown in this language.
function noteParts(note) {
  return note.split("`").map((part, index) => {
    if (index % 2 === 0) return part;
    if (!ids.includes(part)) return el("code", { textContent: part });
    const link = el("a", { className: "ref", href: "#" + part, textContent: part, title: NODES[part].label[lang] });
    link.addEventListener("click", (event) => {
      // A click with a modifier key opens the address of the node in a new tab or window.
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      select(part);
    });
    return link;
  });
}

// A layout is worked out once for each graph that gets drawn.
const layouts = new Map();
let drawn = null;

// Draws the graph to show, and says whether it differs from the one in place.
function draw() {
  const graph = shownGraph();
  const key = [lang, ideasOnly ? "ideas" : "", focused ?? "", focused ? "" : topic ?? "", !focused && milestonesOnly ? "milestones" : ""].join(" ");
  if (key === drawn) return false;
  drawn = key;
  shown = graph.list;
  shownRequires = graph.links;
  Object.values(nodeEls).forEach((button) => button.remove());
  svg.replaceChildren();
  nodeEls = {};
  edgeEls = [];
  if (!layouts.has(key)) layouts.set(key, layout(shown, shownRequires));
  const { pos, routes, width, height } = layouts.get(key);
  size = { width, height };
  canvas.style.width = width + "px";
  canvas.style.height = height + "px";
  svg.setAttribute("width", width);
  svg.setAttribute("height", height);
  for (const id of shown) {
    for (const req of shownRequires[id]) {
      // From the bottom of the prerequisite, straight down through each
      // waypoint's row, to the top of the node.
      const stops = [[pos[req].x + NODE_W / 2, pos[req].y + NODE_H]];
      for (const waypoint of routes[req + " " + id]) {
        stops.push([waypoint.x, waypoint.y], [waypoint.x, waypoint.y + NODE_H]);
      }
      stops.push([pos[id].x + NODE_W / 2, pos[id].y]);
      let d = `M${stops[0]}`;
      for (let k = 1; k < stops.length; k++) {
        const [x1, y1] = stops[k - 1], [x2, y2] = stops[k];
        const bend = (y2 - y1) / 2;
        d += k % 2 ? ` C${x1},${y1 + bend} ${x2},${y2 - bend} ${x2},${y2}` : ` L${x2},${y2}`;
      }
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      path.setAttribute("d", d);
      // Dashed when the link holds through examples only: one that examples of
      // the node require or, between nodes that a filter keeps, one that
      // passes through such a link.
      const kind = belowAsIdea(id).has(req) ? "edge " : "edge examples ";
      path.setAttribute("class", kind);
      svg.append(path);
      edgeEls.push({ path, kind, from: req, to: id });
    }
    const button = el("button", { type: "button", className: "node" });
    Object.assign(button.style, {
      left: pos[id].x + "px", top: pos[id].y + "px", width: NODE_W + "px", height: NODE_H + "px",
    });
    button.addEventListener("click", (event) => { event.stopPropagation(); select(id); });
    button.addEventListener("dblclick", (event) => { event.stopPropagation(); focusOn(focused === id ? null : id); });
    canvas.append(button);
    nodeEls[id] = button;
  }
  return true;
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

// The examples of a node, or its non-examples, each with what it requires of its own.
function caseList(list, label) {
  return el("ul", {}, list.map((example) => {
    // What the example requires of its own, among the nodes of this language.
    const needs = (example.requires ?? []).filter((id) => ids.includes(id));
    return el("li", { textContent: example[lang] }, needs.length ? [
      el("div", { className: "needs" }, [el("span", { textContent: label }), linkList(needs, "before")]),
    ] : []);
  }));
}

function render() {
  const t = TEXT[lang];
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-t]").forEach((n) => { n.textContent = t[n.dataset.t]; });
  document.querySelectorAll(".lang button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.lang === lang));
  searchInput.placeholder = t.search;
  searchInput.setAttribute("aria-label", t.search);
  zoomOutButton.title = t.zoomOut;
  zoomOutButton.setAttribute("aria-label", t.zoomOut);
  zoomInButton.title = t.zoomIn;
  zoomInButton.setAttribute("aria-label", t.zoomIn);
  zoomOutButton.parentElement.setAttribute("aria-label", t.zoomGroup);
  showZoom();
  focusButton.textContent = t.focus;
  focusButton.title = !focused ? t.focusTitle : topic ? t.focusLeaveToTopic : milestonesOnly ? t.focusLeaveToMilestones : t.focusLeave;
  focusButton.setAttribute("aria-pressed", focused !== null);
  focusButton.disabled = !focused && !selected;
  topicSelect.setAttribute("aria-label", t.topic);
  topicSelect.replaceChildren(
    el("option", { value: "", textContent: t.allTopics }),
    ...Object.keys(TOPICS).map((name) => {
      // The count is of what choosing the topic would draw.
      const only = milestonesOnly && !focused;
      const count = ids.filter((id) => (NODES[id].topics ?? []).includes(name) && (!only || isMilestone(id))).length;
      return el("option", { value: name, textContent: `${TOPICS[name][lang] ?? name} (${count})` });
    }),
  );
  topicSelect.value = topic ?? "";
  topicSelect.classList.toggle("on", topic !== null && !focused);
  milestonesButton.textContent = t.milestones;
  milestonesButton.title = milestonesOnly ? t.milestonesLeave : t.milestonesTitle;
  milestonesButton.setAttribute("aria-pressed", milestonesOnly && !focused);
  ideasButton.textContent = t.ideas;
  ideasButton.title = ideasOnly ? t.ideasLeave : t.ideasTitle;
  ideasButton.setAttribute("aria-pressed", ideasOnly);

  const before = selected ? ancestors(selected) : new Set();
  const after = selected ? descendants(selected) : new Set();
  const state = (id) => id === selected ? "selected" : before.has(id) ? "before" : after.has(id) ? "after" : selected ? "dim" : "";
  for (const id of shown) {
    const badges = (NODES[id].flags ?? []).map((flag) => el("span", { className: "badge flag-" + flag, title: t.flagNames[flag] ?? flag }));
    nodeEls[id].replaceChildren(NODES[id].label[lang], el("span", { className: "badges" }, badges));
    nodeEls[id].className = "node " + state(id) + (NODES[id].kind ? " kind-" + NODES[id].kind : "");
  }
  for (const { path, kind, from, to } of edgeEls) {
    const onBefore = (to === selected || before.has(to)) && before.has(from);
    const onAfter = (from === selected || after.has(from)) && after.has(to);
    path.setAttribute("class", kind + (onBefore ? "before" : onAfter ? "after" : selected ? "dim" : ""));
  }

  panel.replaceChildren();
  if (!selected) {
    if (filtered() && !focused) {
      const name = topic && (TOPICS[topic][lang] ?? topic);
      const hint = !milestonesOnly ? t.topicHint(name, shown.length)
        : topic ? t.topicMilestonesHint(name, shown.length) : t.milestonesHint(shown.length);
      panel.append(el("p", { textContent: hint, style: "margin-bottom: 12px" }));
    }
    panel.append(el("p", { className: "empty", textContent: t.hint }));
    return;
  }
  const node = NODES[selected];
  const linked = requires[selected];
  const direct = [...linked.filter((id) => !byExamples[selected].has(id)), ...beside[selected]];
  const indirect = [...before].filter((id) => !linked.includes(id));
  panel.append(
    el("h2", { textContent: node.label[lang] }),
    el("div", { className: "id", textContent: selected }),
  );
  const sep = lang === "fr" ? " : " : ": ";
  const aliases = node.aliases?.[lang];
  if (aliases?.length) panel.append(el("p", { className: "aliases", textContent: t.aliases + sep + aliases.join(", ") }));
  if (node.kind) panel.append(el("p", { className: "aliases", textContent: t.kind + sep + (t.kinds[node.kind] ?? node.kind) }));
  const flags = (node.flags ?? []).map((flag) => t.flagNames[flag] ?? flag);
  if (flags.length) panel.append(el("p", { className: "aliases", textContent: t.flags + sep + flags.join(", ") }));
  const topics = (node.topics ?? []).map((topic) => TOPICS[topic]?.[lang] ?? topic);
  if (topics.length) panel.append(el("p", { className: "aliases", textContent: t.topics + sep + topics.join(", ") }));
  // Counts everything downstream, not only the nodes that require it directly.
  if (after.size) panel.append(el("p", { className: "aliases", textContent: t.buildOn(after.size) }));
  panel.append(
    el("p", { textContent: node.description[lang], style: "margin-top: 12px" }),
    el("h3", { textContent: t.examples }), caseList(node.examples, t.exampleRequires),
  );
  if (node["non-examples"]?.length) panel.append(el("h3", { textContent: t.nonExamples }), caseList(node["non-examples"], t.nonExampleRequires));
  panel.append(el("h3", { textContent: t.requires }), linkList(direct, "before"));
  // `direct` is a part of `before` with nothing twice, so this asks whether there is more.
  if (before.size > direct.length) panel.append(el("h3", { textContent: t.allBefore }), linkList([...linked, ...indirect], "before"));
  panel.append(el("h3", { textContent: t.requiredBy }), linkList([...requiredBy[selected], ...besideBy[selected]], "after"));
  const notes = node.notes?.[lang];
  if (notes?.length) panel.append(
    el("h3", { textContent: t.notes }),
    el("ul", { className: "notes" }, notes.map((note) => el("li", {}, noteParts(note)))),
  );
  if (node.sources?.length) panel.append(
    el("h3", { textContent: t.sources }),
    el("ul", { className: "notes" }, node.sources.map((source) => el("li", {}, [
      el("a", { textContent: source.title, href: source.url, target: "_blank", rel: "noopener noreferrer" }),
    ]))),
  );
}

// The address of what is shown: ?topic=name for the topic, ?view=milestones
// for the milestones alone (or both, joined by &), and #node-id for the
// selection. The focus is not part of it.
function address() {
  const asked = [topic ? "topic=" + encodeURIComponent(topic) : "", milestonesOnly ? "view=milestones" : ""].filter(Boolean);
  return (asked.length ? "?" + asked.join("&") : "") + (selected ? "#" + selected : "");
}
const addressNow = () => location.search + decodeURIComponent(location.hash);

// Selecting a node records it in the address, with the topic, so that a view
// can be shared as a link and the back button returns to the previous one.
function select(id, record = true) {
  const previous = selected;
  selected = id;
  // A node that the focused drawing does not hold brings the whole graph back.
  if (focused && (!ids.includes(focused) || (id && !shown.includes(id)))) focused = null;
  // A node that a filter does not keep removes that filter, when the filters
  // are what is drawn.
  if (!focused && id && !inTopic(id)) topic = null;
  if (!focused && id && milestonesOnly && !isMilestone(id)) milestonesOnly = false;
  if (record && addressNow() !== address()) history.pushState(null, "", location.pathname + address());
  // A new drawing is brought to a scale that fits, and centered on the node
  // that is selected or was just left.
  const redrawn = draw();
  if (redrawn) setZoom(askedZoom, undefined, false);
  render();
  const where = redrawn ? "center" : "nearest";
  const target = nodeEls[id] ?? (redrawn ? nodeEls[previous] : null);
  if (target) target.scrollIntoView({ block: where, inline: where });
  // A new drawing with no node to go to is shown from the top, at its middle.
  else if (redrawn) scroller.scrollTo((scroller.scrollWidth - scroller.clientWidth) / 2, 0);
}

// Focuses the drawing on a node, or goes back to the whole graph (null). The
// selection stays; a node that gets the focus is selected as well.
function focusOn(id) {
  focused = id;
  select(id ?? selected, id !== null && id !== selected);
}

// Sets the filters: a topic or none (null), and the milestones alone or not.
// The focus is left, and the selection stays if the filters keep it.
function showFiltered(name, milestones) {
  topic = name;
  milestonesOnly = milestones;
  focused = null;
  select(selected && kept(selected) ? selected : null);
}

function selectFromAddress() {
  const asked = new URLSearchParams(location.search);
  const name = asked.get("topic");
  const wanted = name && Object.hasOwn(TOPICS, name) ? name : null;
  const milestones = asked.get("view") === "milestones";
  if (wanted !== topic || milestones !== milestonesOnly) focused = null;
  topic = wanted;
  milestonesOnly = milestones;
  const id = decodeURIComponent(location.hash.slice(1));
  select(ids.includes(id) ? id : null, false);
  // An address that asks for what cannot be shown is put right.
  if (addressNow() !== address()) history.replaceState(null, "", location.pathname + address());
}

// Search by label, alias or id in the current language, ignoring case and accents.
const searchInput = document.getElementById("search");
const results = document.getElementById("results");
let matches = [], active = 0;

const plain = (text) => text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

function findMatches(query) {
  const wanted = plain(query.trim());
  if (!wanted) return [];
  const found = [];
  for (const id of ids) {
    const label = NODES[id].label[lang];
    const aliases = NODES[id].aliases?.[lang] ?? [];
    // Lower is better: start of the label, inside the label, an alias, the id.
    const at = plain(label).indexOf(wanted);
    const alias = aliases.find((name) => plain(name).includes(wanted));
    const score = at === 0 ? 0 : at > 0 ? 1 : alias ? 2 : id.includes(wanted) ? 3 : null;
    if (score !== null) found.push({ id, label, alias: score === 2 ? alias : null, score });
  }
  return found.sort((a, b) => a.score - b.score || a.label.localeCompare(b.label, lang)).slice(0, 8);
}

function showMatches() {
  const open = searchInput.value.trim() !== "";
  results.hidden = !open;
  searchInput.setAttribute("aria-expanded", open);
  results.replaceChildren();
  if (!open) return;
  if (!matches.length) {
    results.append(el("li", { className: "empty", textContent: TEXT[lang].noMatch }));
    return;
  }
  matches.forEach((match, i) => {
    const item = el("li", { textContent: match.label }, match.alias ? [el("small", { textContent: match.alias })] : []);
    item.setAttribute("role", "option");
    item.setAttribute("aria-selected", i === active);
    // mousedown, not click: it comes before the field loses focus.
    item.addEventListener("mousedown", (event) => { event.preventDefault(); choose(match.id); });
    results.append(item);
  });
}

function closeSearch() {
  searchInput.value = "";
  matches = [];
  showMatches();
}

function choose(id) {
  closeSearch();
  searchInput.blur();
  select(id);
  nodeEls[id].scrollIntoView({ block: "center", inline: "center" });
}

searchInput.addEventListener("input", () => {
  matches = findMatches(searchInput.value);
  active = 0;
  showMatches();
});
searchInput.addEventListener("keydown", (event) => {
  if (event.key === "ArrowDown" || event.key === "ArrowUp") {
    event.preventDefault();
    if (matches.length) active = (active + (event.key === "ArrowDown" ? 1 : matches.length - 1)) % matches.length;
    showMatches();
  } else if (event.key === "Enter" && matches.length) {
    choose(matches[active].id);
  } else if (event.key === "Escape") {
    event.stopPropagation(); // do not clear the selection as well
    closeSearch();
  }
});
searchInput.addEventListener("blur", closeSearch);

// Zooming scales the drawing as a whole; the layout does not change. At full
// size the labels are readable; zoomed out, the graph is a map on which the
// selected path and the flags still show.
const scroller = document.getElementById("scroll");
const zoomOutButton = document.getElementById("zoom-out");
const zoomInButton = document.getElementById("zoom-in");
const zoomFitButton = document.getElementById("zoom-fit");
const focusButton = document.getElementById("focus");
const topicSelect = document.getElementById("topic");
const milestonesButton = document.getElementById("milestones");
const ideasButton = document.getElementById("ideas");
const ZOOM_MAX = 1, ZOOM_STEP = 1.25;
let zoom = 1;
// The scale the reader last chose. A drawing that does not fit at that scale,
// or is smaller than it, is shown at another one, and this one comes back
// with the next drawing.
let askedZoom = 1;

// The padding around the graph, which does not scale with it.
function padding() {
  const style = getComputedStyle(scroller);
  return {
    left: parseFloat(style.paddingLeft), right: parseFloat(style.paddingRight),
    top: parseFloat(style.paddingTop), bottom: parseFloat(style.paddingBottom),
  };
}

// The scale at which the whole graph fits in the window.
function fitZoom() {
  if (!size.width || !size.height) return ZOOM_MAX;
  const pad = padding();
  const roomX = scroller.clientWidth - pad.left - pad.right;
  const roomY = scroller.clientHeight - pad.top - pad.bottom;
  return Math.min(ZOOM_MAX, roomX / size.width, roomY / size.height);
}

// The middle button goes to the whole graph, and from there back to full size.
function showZoom() {
  const smallest = fitZoom();
  zoomOutButton.disabled = zoom <= smallest;
  zoomInButton.disabled = zoom >= ZOOM_MAX;
  zoomFitButton.disabled = smallest >= ZOOM_MAX;
  zoomFitButton.textContent = zoom <= smallest && smallest < ZOOM_MAX ? TEXT[lang].zoomFull : TEXT[lang].zoomFit;
}

// Changes the scale while keeping in place the point under `anchor` (a
// position in the window), or the center of the view when there is none.
// `chosen` says whether the reader asked for this scale.
function setZoom(value, anchor, chosen = true) {
  const next = Math.min(ZOOM_MAX, Math.max(fitZoom(), value));
  if (chosen) askedZoom = next;
  const view = scroller.getBoundingClientRect(), pad = padding();
  const atX = anchor ? anchor.x - view.left : scroller.clientWidth / 2;
  const atY = anchor ? anchor.y - view.top : scroller.clientHeight / 2;
  const graphX = (scroller.scrollLeft + atX - pad.left) / zoom;
  const graphY = (scroller.scrollTop + atY - pad.top) / zoom;
  zoom = next;
  canvas.style.zoom = zoom;
  scroller.scrollLeft = graphX * zoom + pad.left - atX;
  scroller.scrollTop = graphY * zoom + pad.top - atY;
  showZoom();
}

zoomOutButton.addEventListener("click", () => setZoom(zoom / ZOOM_STEP));
zoomInButton.addEventListener("click", () => setZoom(zoom * ZOOM_STEP));
zoomFitButton.addEventListener("click", () => setZoom(zoom <= fitZoom() ? ZOOM_MAX : fitZoom()));
// The window changing size changes the scale at which the graph fits.
window.addEventListener("resize", () => setZoom(askedZoom, undefined, false));
// Ctrl or Cmd with the wheel, which is also what a pinch on a trackpad sends.
scroller.addEventListener("wheel", (event) => {
  if (!event.ctrlKey && !event.metaKey) return;
  event.preventDefault();
  setZoom(zoom * Math.exp(-event.deltaY * 0.01), { x: event.clientX, y: event.clientY });
}, { passive: false });

document.querySelectorAll(".lang button").forEach((b) => b.addEventListener("click", () => {
  lang = b.dataset.lang;
  buildView();
  // Redraws, since the graph is not the same in both languages.
  select(selected && ids.includes(selected) ? selected : null);
}));
focusButton.addEventListener("click", () => focusOn(focused ? null : selected));
topicSelect.addEventListener("change", () => showFiltered(topicSelect.value || null, milestonesOnly));
// While a focus is drawn the button is not pressed, and brings the milestones back.
milestonesButton.addEventListener("click", () => showFiltered(topic, focused ? true : !milestonesOnly));
ideasButton.addEventListener("click", () => {
  ideasOnly = !ideasOnly;
  buildView();
  // Redraws, since the two graphs do not have the same links. A selection
  // that the focused drawing no longer holds goes back to the focused node.
  const family = focused ? new Set([focused, ...ancestors(focused), ...descendants(focused)]) : null;
  select(family && selected && !family.has(selected) ? focused : selected);
});
document.getElementById("scroll").addEventListener("click", () => select(null));
// A double click on the background leaves the focused drawing.
document.getElementById("scroll").addEventListener("dblclick", () => { if (focused) focusOn(null); });
// Escape clears the selection, then leaves the focused drawing, then the filters.
document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  if (selected) select(null);
  else if (focused) focusOn(null);
  else if (filtered()) showFiltered(null, false);
});
window.addEventListener("popstate", selectFromAddress);

buildView();
selectFromAddress();
