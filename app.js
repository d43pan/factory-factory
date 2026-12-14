/* Factory Factory: diagram, pattern viewer and builder. No dependencies. */
(() => {
  "use strict";

  // ---------- the twelve parts (plus the Hammer Test) ----------
  const PARTS = [
    { n: "00", name: "Hammer Test", row: -1, sub: "need a factory?",
      what: "The valve before the hopper. A factory pays off only when you make the same specifiable thing many times and the line costs less than doing it by hand.",
      asks: ["Will you make this dozens of times?", "Can you write down what good looks like first?", "Is the line cheaper than a person with a hammer?"],
      miss: "You build a hammer factory factory to make one spice rack." },
    { n: "01", name: "Charter", row: 0, sub: "what & for whom",
      what: "What the factory makes, for whom, what counts as one finished unit, and what it refuses to make.",
      asks: ["Product, as a noun", "Customer", "Unit of output", "Throughput target", "Out of scope"],
      miss: "A factory that makes everything makes nothing. It runs around the clock and nobody can say what it's for." },
    { n: "02", name: "Raw Materials", row: 0, sub: "inputs & provenance",
      what: "What arrives at the loading dock: sources, format, volume, and how you know each input is genuine and allowed.",
      asks: ["Sources", "Format", "Volume and burstiness", "Provenance"],
      miss: "The line starves. Stations sit idle, still burning budget." },
    { n: "03", name: "Intake", row: 0, sub: "work orders & queue",
      what: "How a raw input becomes a work order: trigger, required fields, triage at the door, and the queue it waits in.",
      asks: ["Trigger", "Work order fields", "Triage and dedupe", "Queue order"],
      miss: "Work arrives by shouting. Whoever yells loudest gets built." },
    { n: "04", name: "Blueprint", row: 0, sub: "spec & acceptance",
      what: "What a good finished unit looks like, written down before work starts: a spec template, testable acceptance criteria, golden examples and anti-examples.",
      asks: ["Spec format", "Acceptance criteria", "Examples", "Anti-examples"],
      miss: "Every unit comes out different, and QA can't fail anything because nothing was promised." },
    { n: "05", name: "Stations", row: 1, sub: "one job each",
      what: "The steps on the line. Each station has one job, one worker (agent, script or human), a defined input and output, and can be rerun alone.",
      asks: ["Station list in order", "Worker per station", "Input and output per station"],
      miss: "There's one big station called “magic”. When it breaks, everything breaks." },
    { n: "06", name: "Tooling", row: 1, sub: "tools & prompts",
      what: "What each worker has in its hands: tools and APIs, instructions and skills, which model at which station, and jigs that make the right thing easy.",
      asks: ["Tools", "Instructions", "Models per station", "Templates and fixtures"],
      miss: "Workers do everything by hand. You have built a very expensive person." },
    { n: "07", name: "Foreman", row: 1, sub: "orchestration",
      what: "Who decides what runs next: the pipeline or DAG, routing, what happens on failure, and how many units are on the line at once.",
      asks: ["Orchestration", "Routing", "Retries and escalation", "Concurrency"],
      miss: "Stations run in whatever order they wake up, and half-finished units pile up between them." },
    { n: "08", name: "Quality Gate", row: 1, sub: "tests & evals",
      what: "How a unit earns the right to leave: checks tied to each acceptance criterion, someone who can say no, a reject path, and human sampling.",
      asks: ["Checks per criterion", "Gate owner", "Reject path", "Human sampling rate"],
      miss: "You now make hammers out of cheese, at scale." },
    { n: "09", name: "Shipping Dock", row: 2, sub: "deliver & recall",
      what: "How finished units reach the customer: destination, packaging, release rule, and how to recall a bad one.",
      asks: ["Destination", "Packaging", "Release rule", "Rollback"],
      miss: "Finished goods stack up in the warehouse. Nobody receives them and nobody knows they exist." },
    { n: "10", name: "Ledger", row: 2, sub: "runs & costs",
      what: "What gets written down every run: a log of every unit and station, cost per unit, traces to replay failures, and one health dashboard.",
      asks: ["Run log", "Cost per unit", "Traces", "Dashboard"],
      miss: "Nobody knows what the factory costs, what ran, or what failed last Tuesday." },
    { n: "11", name: "Feedback Loop", row: 2, sub: "signal → blueprint",
      what: "How what happens after shipping changes what gets built next: a downstream signal, the part it updates, a review cadence, and a growing regression set.",
      asks: ["Downstream signal", "Which part it updates", "Cadence", "Regression set"],
      miss: "The factory makes exactly the same mistakes, faster, forever." },
    { n: "12", name: "Governor", row: 2, sub: "caps & kill switch",
      what: "What stops the factory: hard budget caps, rate limits, actions that always need a human, and a kill switch someone can pull in under a minute.",
      asks: ["Budget caps", "Rate limits", "Human approvals", "Kill switch"],
      miss: "It runs all weekend, and the invoice arrives Monday." },
  ];
  window.FF_PARTS = PARTS;

  const $ = (s) => document.querySelector(s);
  const SVGNS = "http://www.w3.org/2000/svg";
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  function el(tag, attrs = {}, parent) {
    const e = document.createElementNS(SVGNS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "text") e.textContent = v; else e.setAttribute(k, v);
    }
    if (parent) parent.appendChild(e);
    return e;
  }

  // ---------- diagram ----------
  const state = { out: new Set(), sel: "01", hammer: false };
  const svg = $("#diagram");
  // Two layouts of the same machine: wide for desktop, tall for phones (the wide one
  // shrinks its 13px labels to ~4px on a phone). Everything below reads its geometry from L.
  const WIDE = {
    view: "0 0 1000 580", mod: { w: 134, h: 80 }, cols: 4,
    rowY: [118, 240, 362], x0: 205, dx: 145, dy: 0,
    hopper: { cx: 90, top: 66 }, valve: { cx: 90, cy: 215 },
    inBelt: "M90,150 V196 M90,234 V280 H190",
    machine: { x: 190, y: 40, w: 600, h: 440 }, title: { x: 300, y: 50, w: 380 },
    chute: "M790,400 H810", bay: { dx: 0, dy: 0 }, out: { x: 897, y: 186, anchor: "middle" },
    feedback: "M897,432 V540 H40 V110 H62", fbLabel: [{ x: 470, y: 560 }], fbX: { x: 600, y: 545 },
  };
  const TALL = {
    view: "0 0 360 1112", mod: { w: 146, h: 66 }, cols: 2,
    rowY: [252, 442, 632], x0: 30, dx: 158, dy: 76,
    hopper: { cx: 180, top: 44 }, valve: { cx: 180, cy: 152 },
    inBelt: "M180,128 V133 M180,171 V182",
    machine: { x: 16, y: 182, w: 328, h: 620 }, title: { x: 36, y: 192, w: 288 },
    chute: "M180,802 V820", bay: { dx: -717, dy: 624 }, out: { x: 870, y: 191, anchor: "end" },
    feedback: "M180,1056 V1068 H6 V92 H134", fbLabel: [{ x: 180, y: 1088 }, { x: 180, y: 1104 }], fbX: { x: 170, y: 1073 },
  };
  const mq = window.matchMedia("(max-width: 640px)");
  let L = mq.matches ? TALL : WIDE;
  mq.addEventListener("change", () => { L = mq.matches ? TALL : WIDE; refresh(); });
  const ROWS = ["Define", "Make", "Run and learn"];

  function drawDiagram() {
    svg.textContent = "";
    svg.setAttribute("viewBox", L.view);
    const tall = L === TALL;
    const fb = !state.out.has("11");

    // feedback pipe (behind everything)
    el("path", { d: L.feedback, class: "belt" + (fb ? "" : " stopped"), "stroke-width": 2.5 }, svg);
    const fbText = fb ? ["11 · Feedback: shipped results flow back to the blueprint"] : ["11 · Feedback loop broken: nothing learned"];
    const lines = tall && fb ? ["11 · Feedback: shipped results", "flow back to the blueprint"] : fbText;
    lines.forEach((t, i) => el("text", { x: L.fbLabel[0].x, y: (L.fbLabel[i] || L.fbLabel[0]).y, "text-anchor": "middle", class: fb ? "lbl" : "lbl bad", "font-size": 12, text: t }, svg));
    if (!fb) el("text", { x: L.fbX.x, y: L.fbX.y, class: "bad", "font-size": 20, text: "✕" }, svg);

    // hopper
    const hx = L.hopper.cx, ht = L.hopper.top;
    el("text", { x: hx, y: ht - 26, "text-anchor": "middle", class: "lbl", "font-size": 11, text: "In: a domain," }, svg);
    el("text", { x: hx, y: ht - 12, "text-anchor": "middle", class: "lbl", "font-size": 11, text: "raw materials" }, svg);
    el("polygon", { points: `${hx - 70},${ht} ${hx + 70},${ht} ${hx + 25},${ht + 84} ${hx - 25},${ht + 84}`, class: "hopper" }, svg);
    for (let i = 0; i < 5; i++) {
      const bx = hx - 42 + i * 17, by = ht + 10 + (i % 2) * 10;
      el("rect", { x: bx, y: by, width: 11, height: 11, class: "ore", transform: `rotate(${i * 17} ${bx + 5} ${by + 5})` }, svg);
    }
    el("path", { d: L.inBelt, class: "belt" + (state.hammer ? " stopped" : "") }, svg);

    // 00 hammer test valve
    const { cx, cy } = L.valve;
    const v = el("g", { class: "mod valve" + (state.sel === "00" ? " sel" : "") + (state.hammer ? " on" : ""), tabindex: 0, role: "button", "data-n": "00",
      "aria-label": "Part 00, Hammer Test" }, svg);
    el("circle", { cx, cy, r: 19, class: "body" }, v);
    el("text", { x: cx, y: cy + 5, "text-anchor": "middle", class: "n", text: "00" }, v);
    el("text", { x: cx + 30, y: cy - 9, class: "t", "font-size": 11, text: "Hammer" }, v);
    el("text", { x: cx + 30, y: cy + 5, class: "t", "font-size": 11, text: "test" }, v);
    el("text", { x: cx + 30, y: cy + 19, class: "s", "font-size": 10, text: state.hammer ? "→ no" : "→ yes" }, v);

    // machine body
    const M = L.machine, T = L.title;
    el("rect", { x: M.x, y: M.y, width: M.w, height: M.h, class: "machine" }, svg);
    el("rect", { x: T.x, y: T.y, width: T.w, height: 28, class: "plate-bg" }, svg);
    el("text", { x: T.x + T.w / 2, y: T.y + 19, "text-anchor": "middle", class: "plate-t", "font-size": tall ? 12 : 13,
      text: "Abstract factory factory · FF-12" }, svg);

    const rowW = (L.cols - 1) * L.dx + L.mod.w;
    ROWS.forEach((label, r) => {
      const y = L.rowY[r];
      el("text", { x: L.x0, y: y - 10, class: "lbl row", "font-size": 11, text: label }, svg);
      const rowParts = PARTS.filter((p) => p.row === r);
      const broken = rowParts.some((p) => state.out.has(p.n)) || state.hammer;
      const lines = Math.ceil(rowParts.length / L.cols);
      const by = y + (lines - 1) * L.dy + L.mod.h + 12;
      el("line", { x1: L.x0, y1: by, x2: L.x0 + rowW, y2: by, class: "belt" + (broken ? " stopped" : "") }, svg);
      if (r < 2) el("path", { d: `M${L.x0 + rowW},${by} h8 v${L.rowY[r + 1] - by + 10} H${L.x0 - 6}`, class: "belt" + (broken ? " stopped" : ""), opacity: .6 }, svg);
      rowParts.forEach((p, i) => drawModule(p, L.x0 + (i % L.cols) * L.dx, y + Math.floor(i / L.cols) * L.dy));
    });

    // output chute + bay (drawn in wide coordinates, moved into place for the tall layout)
    el("path", { d: L.chute, class: "belt" + (defects().length || state.hammer ? " stopped" : "") }, svg);
    const bay = el("g", { transform: `translate(${L.bay.dx} ${L.bay.dy})` }, svg);
    el("text", { x: L.out.x, y: L.out.y, "text-anchor": L.out.anchor, class: "lbl", "font-size": 11, text: "Out:" }, bay);
    el("rect", { x: 810, y: 196, width: 175, height: 236, class: "bay" }, bay);
    drawOutput(bay);

    svg.querySelectorAll(".mod").forEach((g) => {
      g.addEventListener("click", () => select(g.dataset.n));
      g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); select(g.dataset.n); } });
    });
    renderVerdict();
  }

  function drawModule(p, x, y) {
    const out = state.out.has(p.n);
    const { w, h } = L.mod;
    const g = el("g", { class: "mod" + (out ? " out" : "") + (state.sel === p.n ? " sel" : ""), tabindex: 0, role: "button", "data-n": p.n,
      "aria-label": `Part ${p.n}, ${p.name}${out ? ", removed" : ", installed"}` }, svg);
    el("rect", { class: "body", x, y, width: w, height: h, rx: 2 }, g);
    el("text", { class: "n", x: x + 10, y: y + 18, text: p.n }, g);
    el("text", { class: "t", x: x + 10, y: y + Math.round(h * 0.575), text: p.name }, g);
    el("text", { class: "s", x: x + 10, y: y + Math.round(h * 0.8), text: out ? "empty socket" : p.sub }, g);
    // bolts
    if (!out) [[6, 6], [w - 6, 6], [6, h - 6], [w - 6, h - 6]].forEach(([bx, by]) =>
      el("circle", { cx: x + bx, cy: y + by, r: 1.8, class: "bolt" }, g));
    else el("text", { x: x + w - 22, y: y + 22, class: "bad", "font-size": 16, text: "✕" }, g);
  }

  function drawOutput(parent) {
    const g = el("g", {}, parent);
    if (state.hammer) {
      el("rect", { x: 890, y: 260, width: 14, height: 120, rx: 3, class: "hammer" }, g);
      el("path", { d: "M858,236 h78 v26 h-78 z M936,240 q20,4 26,18", class: "hammer" }, g);
      el("text", { x: 897, y: 405, "text-anchor": "middle", class: "hammer-t", "font-size": 12, text: "Just buy a hammer" }, g);
      return;
    }
    const d = defects();
    const ok = d.length === 0;
    const b = el("g", { class: ok ? "plant" : "plant bad", transform: ok ? "" : `rotate(${Math.min(4 + d.length * 1.5, 14)} 897 360)` }, g);
    // sawtooth factory
    el("path", { d: "M830,390 V318 l22,-22 v22 l22,-22 v22 l22,-22 v22 l22,-22 v22 h27 V390 Z", class: "wall" }, b);
    el("rect", { x: 940, y: 262, width: 14, height: 56, class: "wall" }, b);
    [0, 1, 2].forEach((i) => el("rect", { x: 842 + i * 32, y: 340, width: 18, height: 14, class: "window" }, b));
    el("rect", { x: 935, y: 356, width: 18, height: 34, class: "door" }, b);
    // smoke
    [0, 1, 2].forEach((i) => {
      const c = el("circle", { cx: 947, cy: 252, r: 7, class: ok ? "smoke" : "smoke bad" }, g);
      c.style.animationDelay = `${i}s`;
      c.style.transformOrigin = "947px 252px";
    });
    // conveyor + crates
    el("line", { x1: 825, y1: 412, x2: 975, y2: 412, class: "floor" }, g);
    if (ok) [0, 1, 2].forEach((i) => {
      const cr = el("rect", { x: 830, y: 398, width: 12, height: 12, class: "crate" }, g);
      cr.style.animationDelay = `${-i * 0.8}s`;
    });
    el("text", { x: 897, y: 222, "text-anchor": "middle", class: ok ? "status ok" : "status bad", "font-size": 13, text: ok ? "Your factory" : "Defective" }, g);
    el("text", { x: 897, y: 238, "text-anchor": "middle", class: "lbl", "font-size": 10.5,
      text: ok ? "12 / 12 parts" : `${12 - d.length} / 12 parts` }, g);
  }

  const defects = () => PARTS.filter((p) => p.n !== "00" && state.out.has(p.n));

  function renderVerdict() {
    const v = $("#verdict");
    if (state.hammer) {
      v.className = "verdict hammer";
      v.innerHTML = 'Output: a hammer. Part 00 says you don\'t need a factory. <a href="#hammers">Pick a hammer</a> and go build the spice rack.';
      return;
    }
    const d = defects();
    if (!d.length) {
      v.className = "verdict ok";
      v.textContent = "Output: a working factory. It takes in work, makes units to spec, checks them, ships them, learns from them, and stops when told.";
      return;
    }
    v.className = "verdict bad";
    const shown = d.slice(0, 3).map((p) => `${p.n} ${p.name}: ${p.miss}`);
    v.innerHTML = `Output: a defective factory, ${d.length} part${d.length > 1 ? "s" : ""} missing.<br>` +
      shown.map(esc).join("<br>") + (d.length > 3 ? `<br>…and ${d.length - 3} more.` : "");
  }

  function renderPanel() {
    const p = PARTS.find((x) => x.n === state.sel);
    const out = state.out.has(p.n);
    let btn;
    if (p.n === "00") btn = `<button type="button" id="panel-act">${state.hammer ? "Actually, I need a factory" : "Fail the Hammer Test"}</button>`;
    else btn = `<button type="button" id="panel-act">${out ? "Install this part" : "Pull this part out"}</button>`;
    $("#panel").innerHTML = `
      <div class="num">${p.n}</div>
      <h3>${esc(p.name)}</h3>
      <p class="what">${esc(p.what)}</p>
      <h4>The pattern must answer</h4>
      <ul>${p.asks.map((a) => `<li>${esc(a)}</li>`).join("")}</ul>
      <h4>Without it</h4>
      <p class="miss">${esc(p.miss)}</p>
      ${partHammerList(p.n)}
      ${btn}`;
    $("#panel-act").addEventListener("click", () => {
      if (p.n === "00") setHammer(!state.hammer);
      else { out ? state.out.delete(p.n) : state.out.add(p.n); refresh(); }
    });
  }

  function partHammerList(n) {
    const hs = (window.ffHammers || []).filter((h) => (h.parts || []).includes(n));
    if (!hs.length) return "";
    return `<h4>Hammers for just this part</h4><ul class="part-hammers">${hs.map((h) =>
      `<li><a href="${esc(h.url)}" rel="noopener">${esc(h.name)}</a> <span class="by">by ${esc(h.credit)}</span></li>`).join("")}</ul>` +
      `<p class="part-more"><a href="#hammers-part-${esc(n)}">What each one does, and when you'd outgrow it</a></p>`;
  }
  function select(n) { state.sel = n; refresh(); const g = svg.querySelector(`[data-n="${n}"]`); if (g) g.focus(); }
  function setHammer(on) {
    state.hammer = on;
    const b = $("#hammer-toggle");
    b.setAttribute("aria-pressed", String(on));
    b.textContent = on ? "Hammer Test: just buy a hammer" : "Hammer Test: needs a factory";
    refresh();
  }
  function refresh() { drawDiagram(); renderPanel(); }

  $("#sabotage").addEventListener("click", () => {
    const left = PARTS.filter((p) => p.n !== "00" && !state.out.has(p.n));
    if (!left.length) return;
    const p = left[Math.floor(Math.random() * left.length)];
    state.out.add(p.n); state.sel = p.n; refresh();
  });
  $("#reset").addEventListener("click", () => { state.out.clear(); setHammer(false); });
  $("#hammer-toggle").addEventListener("click", () => setHammer(!state.hammer));
  refresh();

  // ---------- markdown ----------
  function safeUrl(u) {
    u = u.trim();
    return /^(https?:|mailto:|#|\.{0,2}\/|[\w-]+(\.[\w-]+)*(\/|$|#|\?))/i.test(u) && !/^javascript:/i.test(u) ? u : "#";
  }
  function inline(s) {
    const codes = [];
    s = s.replace(/`([^`]+)`/g, (_, c) => { codes.push(c); return `\u0000${codes.length - 1}\u0000`; });
    s = esc(s);
    s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, t, u) => `<a href="${esc(safeUrl(u.replace(/&amp;/g, "&")))}">${t}</a>`);
    s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/(^|[^*\w])\*([^*\s][^*]*?)\*(?!\w)/g, "$1<em>$2</em>");
    s = s.replace(/\u0000(\d+)\u0000/g, (_, i) => `<code>${esc(codes[+i])}</code>`);
    return s;
  }
  const isBlockStart = (l, next) => /^(#{1,6}\s|```|>|\s*([-*+]|\d+\.)\s|(-{3,}|\*{3,})\s*$)/.test(l) || (l.startsWith("|") && next && /^\|?\s*:?-{2,}/.test(next));
  function renderMd(src) {
    const L = src.replace(/\r\n?/g, "\n").split("\n");
    const out = [];
    let i = 0;
    while (i < L.length) {
      const l = L[i];
      if (!l.trim()) { i++; continue; }
      if (l.startsWith("```")) {
        const buf = []; i++;
        while (i < L.length && !L[i].startsWith("```")) buf.push(L[i++]);
        i++; out.push(`<pre><code>${esc(buf.join("\n"))}</code></pre>`); continue;
      }
      let m;
      if ((m = l.match(/^(#{1,6})\s+(.*)$/))) { const n = m[1].length; out.push(`<h${n}>${inline(m[2])}</h${n}>`); i++; continue; }
      if (/^(-{3,}|\*{3,})\s*$/.test(l)) { out.push("<hr>"); i++; continue; }
      if (l.startsWith(">")) {
        const buf = [];
        while (i < L.length && L[i].startsWith(">")) buf.push(L[i++].replace(/^>\s?/, ""));
        out.push(`<blockquote>${renderMd(buf.join("\n"))}</blockquote>`); continue;
      }
      if (l.startsWith("|") && L[i + 1] && /^\|?\s*:?-{2,}/.test(L[i + 1])) {
        const cells = (r) => r.trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
        const head = cells(l); i += 2;
        const rows = [];
        while (i < L.length && L[i].startsWith("|")) rows.push(cells(L[i++]));
        out.push(`<table><thead><tr>${head.map((h) => `<th>${inline(h)}</th>`).join("")}</tr></thead><tbody>` +
          rows.map((r) => `<tr>${r.map((c) => `<td>${inline(c)}</td>`).join("")}</tr>`).join("") + "</tbody></table>");
        continue;
      }
      if ((m = l.match(/^\s*([-*+]|\d+\.)\s+/))) {
        const ordered = /\d/.test(m[1]);
        const items = [];
        while (i < L.length && /^\s*([-*+]|\d+\.)\s+/.test(L[i])) {
          let t = L[i++].replace(/^\s*([-*+]|\d+\.)\s+/, "");
          while (i < L.length && L[i].trim() && /^\s{2,}\S/.test(L[i]) && !/^\s*([-*+]|\d+\.)\s+/.test(L[i])) t += " " + L[i++].trim();
          const task = t.match(/^\[( |x|X)\]\s+(.*)$/);
          items.push(task ? `<li class="task"><input type="checkbox" disabled${task[1] !== " " ? " checked" : ""}>${inline(task[2])}</li>` : `<li>${inline(t)}</li>`);
        }
        out.push(ordered ? `<ol>${items.join("")}</ol>` : `<ul>${items.join("")}</ul>`); continue;
      }
      const buf = [];
      while (i < L.length && L[i].trim() && !(buf.length && isBlockStart(L[i], L[i + 1]))) buf.push(L[i++]);
      out.push(`<p>${inline(buf.join(" "))}</p>`);
    }
    return out.join("\n");
  }

  // ---------- patterns ----------
  const REPO = (document.querySelector('meta[name="ff-repo"]') || {}).content || "";
  const gh = (path) => `https://github.com/${REPO}/${path}`;
  const STATUS_LABEL = { template: "template", draft: "draft", "field-tested": "field-tested", "in-production": "in production", cautionary: "cautionary" };
  const cache = {};
  let catalog = [];
  let hammers = [];  // hammers/index.json: single tools for when the Hammer Test says no factory
  let tricks = [];   // tricks/index.json: prompts for when you have the tool and just need a tip
  const getMd = async (slug) => cache[slug] ??= fetch(`patterns/${slug}.md`).then((r) => { if (!r.ok) throw new Error(r.status); return r.text(); });

  // iona-analytics (collect.factoryfactory.dev): pattern opens, copy buttons and outbound links. No-op if blocked.
  const track = (name, props) => { try { if (window.iona) window.iona.track(name, props); } catch { /* ignore */ } };
  document.addEventListener("click", (e) => {
    const a = e.target.closest && e.target.closest("a[href^='http']");
    if (!a || a.host === location.host) return;
    const kind = a.closest(".hammer-group, .part-hammers, .hammer-box") ? "hammer"
      : a.closest(".trick") ? "trick" : a.host.endsWith("github.com") ? "github" : "other";
    track("link_clicked", { href: a.href.slice(0, 300), host: a.host, kind });
  });
  function flash(btn, text) { const o = btn.textContent; btn.textContent = text; setTimeout(() => (btn.textContent = o), 1400); }
  async function copy(text, btn) {
    track("copy_clicked", { what: btn.closest("[id]")?.id || "", text: String(text).slice(0, 80) });
    try { await navigator.clipboard.writeText(text); flash(btn, "Copied"); }
    catch { flash(btn, "Copy blocked"); }
  }
  function download(name, text) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], { type: "text/markdown" }));
    a.download = name; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }

  async function openPattern(slug, scroll = true) {
    const meta = catalog.find((c) => c.slug === slug);
    if (!meta) return;
    track("pattern_opened", { slug });
    const md = await getMd(slug);
    $("#viewer").hidden = false;
    $("#viewer-file").textContent = `patterns/${slug}.md`;
    $("#viewer-body").innerHTML = renderMd(md);
    insertHammerBox(slug);
    const dl = $("#download-md"); dl.href = `patterns/${slug}.md`; dl.setAttribute("download", `${slug}.md`);
    $("#viewer").dataset.slug = slug;
    const parent = meta.based_on && catalog.find((c) => c.slug === meta.based_on);
    $("#viewer-meta").innerHTML = `<b class="st st-${esc(meta.status)}">${esc(STATUS_LABEL[meta.status] || meta.status)}</b> by ${esc(meta.author)}` +
      (parent ? ` · based on <a href="#pattern/${esc(parent.slug)}">${esc(parent.title)}</a>` : "") +
      (meta.source && /^https:\/\//.test(meta.source) ? ` · inspired by <a href="${esc(meta.source)}" rel="noopener">${esc(meta.credit || "the original")}</a>` : "") +
      (meta.original && /^https:\/\//.test(meta.original) && meta.original !== meta.source ? ` (<a href="${esc(meta.original)}" rel="noopener">original post</a>)` : "") +
      ` · <a href="patterns/LICENSE.md">CC BY 4.0</a>`;
    document.querySelectorAll(".sheet .gh").forEach((a) => (a.hidden = !REPO));
    if (REPO) {
      $("#edit-md").href = gh(`edit/main/patterns/${slug}.md`);
      $("#report-md").href = gh(`issues/new?template=field-report.yml&title=${encodeURIComponent(`Field report: ${slug}`)}&pattern=${encodeURIComponent(slug)}`);
    }
    document.querySelectorAll(".card").forEach((c) => c.setAttribute("aria-current", String(c.dataset.slug === slug)));
    if (scroll) $("#viewer").scrollIntoView({ behavior: "smooth", block: "start" });
  }
  const hammerItem = (h) => `<li><a href="${esc(h.url)}" rel="noopener">${esc(h.name)}</a> <span class="by">by ${esc(h.credit)}</span><br>${esc(h.what)}<br><span class="outgrow">Outgrow it when: ${esc(h.outgrow)}</span></li>`;
  function renderHammers() {
    const box = $("#hammer-list");
    if (!box) return;
    const groups = catalog.map((c) => ({ c, hs: hammers.filter((h) => (h.instead_of || []).includes(c.slug)) })).filter((g) => g.hs.length);
    box.innerHTML = groups.length ? groups.map(({ c, hs }) =>
      `<div class="hammer-group" id="hammers-${esc(c.slug)}"><h3>Instead of a <a href="#pattern/${esc(c.slug)}">${esc(c.title)}</a></h3><ul>${hs.map(hammerItem).join("")}</ul></div>`).join("")
      : "<p>No hammers listed yet.</p>";
    const pbox = $("#part-hammer-list");
    if (!pbox) return;
    const pgroups = PARTS.map((p) => ({ p, hs: hammers.filter((h) => (h.parts || []).includes(p.n)) })).filter((g) => g.hs.length);
    pbox.innerHTML = pgroups.map(({ p, hs }) =>
      `<div class="hammer-group" id="hammers-part-${esc(p.n)}"><h3>${esc(p.n)} · ${esc(p.name)}</h3><ul>${hs.map(hammerItem).join("")}</ul></div>`).join("");
  }
  function renderTricks() {
    const box = $("#trick-list");
    if (!box) return;
    box.innerHTML = tricks.length ? tricks.map((t) =>
      `<article class="trick" id="trick-${esc(t.slug)}"><h4>${esc(t.name)}</h4><p>${esc(t.what)}</p>` +
      `<blockquote>${esc(t.prompt)}</blockquote>` +
      `<p class="when"><b>Reach for it when</b> ${esc(t.when)}</p><p class="watch"><b>Watch for</b> ${esc(t.watch_out)}</p>` +
      `<span class="by">From <a href="${esc(t.url)}" rel="noopener">${esc(t.credit)}</a></span></article>`).join("")
      : "<p>No tricks listed yet.</p>";
  }
  function insertHammerBox(slug) {
    const hs = hammers.filter((h) => (h.instead_of || []).includes(slug));
    const body = $("#viewer-body");
    const h00 = [...body.querySelectorAll("h2")].find((h) => /^00\b/.test(h.textContent));
    if (!h00) return;
    let end = h00.nextElementSibling;
    while (end && end.tagName !== "H2" && end.tagName !== "HR") end = end.nextElementSibling;
    const box = document.createElement("aside");
    box.className = "hammer-box";
    box.innerHTML = hs.length
      ? `<b>Failed the Hammer Test? Try a hammer first.</b><ul>${hs.map(hammerItem).join("")}</ul>`
      : `<b>Failed the Hammer Test?</b> No hammer is listed for this one yet. <a href="#hammers">See the hammers</a>, or suggest one.`;
    body.insertBefore(box, end);
  }

  $("#copy-md").addEventListener("click", async (e) => copy(await getMd($("#viewer").dataset.slug), e.currentTarget));
  $("#fork-md").addEventListener("click", () => { $("#start-from").value = $("#viewer").dataset.slug; loadBuilder($("#viewer").dataset.slug, true); $("#build").scrollIntoView({ behavior: "smooth" }); });
  $("#close-viewer").addEventListener("click", () => { $("#viewer").hidden = true; history.replaceState(null, "", "#patterns"); document.querySelectorAll(".card").forEach((c) => c.setAttribute("aria-current", "false")); });

  // ---------- builder ----------
  const STORE = "factory-factory:draft";
  let template = null;
  const keys = () => [...template.sections.keys()];

  function parseSections(md) {
    const res = { title: "", tagline: "", sections: new Map() };
    let cur = null;
    for (const line of md.replace(/\r\n?/g, "\n").split("\n")) {
      let m;
      if (!res.title && (m = line.match(/^# (.+)$/))) { res.title = m[1].trim(); continue; }
      if (!res.tagline && !cur && (m = line.match(/^>\s?(.+)$/))) { res.tagline = m[1].trim(); continue; }
      if ((m = line.match(/^## (\d\d) · (.+)$/))) { cur = m[1]; res.sections.set(cur, { name: m[2].trim(), body: [] }); continue; }
      if (/^## /.test(line) || /^---\s*$/.test(line)) { cur = null; continue; }
      if (cur) res.sections.get(cur).body.push(line);
    }
    for (const s of res.sections.values()) s.body = s.body.join("\n").trim();
    return res;
  }

  function buildFields() {
    const box = $("#fields"); box.textContent = "";
    const cells = $("#meter-cells"); cells.textContent = "";
    for (const [n, s] of template.sections) {
      const f = document.createElement("div"); f.className = "field";
      f.innerHTML = `<h3><b>${n}</b>${esc(s.name)}</h3>`;
      const ta = document.createElement("textarea");
      ta.id = `sec-${n}`; ta.setAttribute("aria-label", `${n} ${s.name}`);
      ta.addEventListener("input", onEdit);
      f.appendChild(ta); box.appendChild(f);
      const c = document.createElement("span"); c.id = `cell-${n}`; c.textContent = n; c.title = s.name; cells.appendChild(c);
    }
  }

  function fill(data) {
    $("#f-title").value = data.title || "";
    $("#f-tagline").value = data.tagline || "";
    for (const n of keys()) { const sec = data.sections instanceof Map ? data.sections.get(n) : data.sections[n]; $(`#sec-${n}`).value = (sec && sec.body) || ""; }
    updateMeter();
  }

  async function loadBuilder(slug, fromUser) {
    const data = parseSections(await getMd(slug));
    if (slug === "factory-factory") { data.title = "My Factory"; data.tagline = ""; }
    fill(data);
    if (fromUser) save();
  }

  const norm = (s) => s.replace(/\s+/g, " ").trim();
  function updateMeter() {
    let done = 0;
    const ns = keys();
    for (const n of ns) {
      const v = $(`#sec-${n}`).value;
      const filled = norm(v) && norm(v) !== norm(template.sections.get(n).body);
      $(`#cell-${n}`).classList.toggle("on", !!filled);
      if (filled) done++;
    }
    $("#meter-text").textContent = `${done} / ${ns.length} parts specified` + (done === ns.length ? ": ready to switch on" : "");
  }

  function compose() {
    const title = $("#f-title").value.trim() || "My Factory";
    const tag = $("#f-tagline").value.trim();
    let md = `# ${title}\n\n` + (tag ? `> ${tag}\n\n` : "");
    for (const [n, s] of template.sections) md += `## ${n} · ${s.name}\n\n${$(`#sec-${n}`).value.trim() || "_TODO_"}\n\n`;
    md += "---\n\nBuilt with Factory Factory: twelve parts plus the Hammer Test.\n";
    return md;
  }
  const slugify = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "factory";

  function save() {
    const d = { title: $("#f-title").value, tagline: $("#f-tagline").value, start: $("#start-from").value, sections: {} };
    for (const n of keys()) d.sections[n] = { body: $(`#sec-${n}`).value };
    try { localStorage.setItem(STORE, JSON.stringify(d)); } catch { /* private mode */ }
  }
  function onEdit() { updateMeter(); save(); }
  ["#f-title", "#f-tagline"].forEach((s) => $(s).addEventListener("input", save));

  $("#start-from").addEventListener("change", (e) => {
    const dirty = keys().some((n) => norm($(`#sec-${n}`).value) !== norm(template.sections.get(n).body) && norm($(`#sec-${n}`).value));
    if (dirty && !confirm("Replace what you've written with this pattern?")) return;
    loadBuilder(e.target.value, true);
  });
  $("#copy-out").addEventListener("click", (e) => copy(compose(), e.currentTarget));
  $("#download-out").addEventListener("click", () => {
    const name = `${slugify($("#f-title").value)}.md`;
    download(name, compose());
    $("#build-msg").textContent = `Saved ${name}`;
  });

  $("#propose-out").addEventListener("click", async (e) => {
    const md = compose();
    try { await navigator.clipboard.writeText(md); } catch { /* fall through to download */ }
    if (REPO) {
      const title = $("#f-title").value.trim() || "My Factory";
      $("#build-msg").textContent = "Markdown copied. Paste it into the form that just opened.";
      window.open(gh(`issues/new?template=new-factory.yml&title=${encodeURIComponent(`New factory: ${title}`)}`), "_blank", "noopener");
    } else {
      download(`${slugify($("#f-title").value)}.md`, md);
      $("#build-msg").textContent = "Downloaded. Add it to patterns/ and open a pull request (see CONTRIBUTING.md).";
    }
  });

  // ---------- boot ----------
  async function boot() {
    try {
      catalog = await fetch("patterns/index.json").then((r) => r.json());
      hammers = await fetch("hammers/index.json").then((r) => (r.ok ? r.json() : [])).catch(() => []);
      window.ffHammers = hammers;
      tricks = await fetch("tricks/index.json").then((r) => (r.ok ? r.json() : [])).catch(() => []);
      template = parseSections(await getMd("factory-factory"));
    } catch {
      $("#catalog").innerHTML = `<p class="mono">Couldn't load <code>patterns/</code>. Serve this folder over HTTP (for example <code>python3 -m http.server</code>) rather than opening the file directly.</p>`;
      return;
    }
    $("#catalog").innerHTML = catalog.map((c) =>
      `<button type="button" class="card" data-slug="${esc(c.slug)}"><span class="k">${esc(c.kind)}</span><b class="st st-${esc(c.status)}">${esc(STATUS_LABEL[c.status] || c.status)}</b><h3>${esc(c.title)}</h3><p>${esc(c.blurb)}</p><span class="by">by ${esc(c.author)}</span></button>`).join("");
    document.querySelectorAll(".card").forEach((b) => b.addEventListener("click", () => { history.replaceState(null, "", `#pattern/${b.dataset.slug}`); openPattern(b.dataset.slug); }));
    renderHammers();
    refresh();
    renderTricks();
    $("#start-from").innerHTML = catalog.map((c) => `<option value="${esc(c.slug)}">${esc(c.title)}</option>`).join("");

    if (REPO) document.querySelectorAll("a[data-gh]").forEach((a) => { a.href = gh(a.dataset.gh); a.target = "_blank"; a.rel = "noopener"; });
    const sl = $("#suggest-link");
    if (sl && REPO) { sl.href = gh("issues/new?template=suggest-link.yml"); sl.target = "_blank"; sl.rel = "noopener"; }
    $("#contrib-links").innerHTML = REPO
      ? `<a class="btn" href="${gh("blob/main/CONTRIBUTING.md")}" target="_blank" rel="noopener">How to contribute</a> <a class="btn" href="${gh("issues/new?template=suggest-link.yml")}" target="_blank" rel="noopener">Suggest a factory link</a> <a class="btn" href="${gh("issues/new?template=new-factory.yml")}" target="_blank" rel="noopener">Propose a factory</a> <a class="btn" href="${gh("issues/new?template=field-report.yml")}" target="_blank" rel="noopener">File a field report</a> <a class="btn" href="${gh("issues/new?template=counterexample.yml")}" target="_blank" rel="noopener">File a counterexample</a>`
      : `How to contribute: see <code>CONTRIBUTING.md</code> in this folder.`;
    buildFields();
    let draft = null;
    try { draft = JSON.parse(localStorage.getItem(STORE)); } catch { /* none */ }
    if (draft && draft.sections) { $("#start-from").value = draft.start || "factory-factory"; fill(draft); }
    else await loadBuilder("factory-factory", false);

    const route = () => { const m = location.hash.match(/^#pattern\/([\w-]+)$/); if (m) openPattern(m[1]); };
    window.addEventListener("hashchange", route);
    route();
  }
  boot();
})();

// ---------- page design switch (original look vs. the design pass) ----------
(function () {
  const link = document.getElementById("look-css");
  const btns = document.querySelectorAll(".look-switch [data-look]");
  function show(look) {
    document.documentElement.dataset.look = look;
    if (link) link.href = look === "before" ? "styles-before.css" : "styles.css";
    btns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.look === look)));
    try { localStorage.setItem("ff-look", look); } catch { /* private mode */ }
  }
  btns.forEach((b) => b.addEventListener("click", () => show(b.dataset.look)));
  btns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.look === (document.documentElement.dataset.look || "after"))));
})();

// Contribute button: always on screen, except while the Contribute section itself is.
(() => {
  const fab = document.getElementById("contribute-fab"), sec = document.getElementById("contribute");
  if (!fab || !sec || !("IntersectionObserver" in window)) return;
  new IntersectionObserver(([e]) => fab.classList.toggle("away", e.isIntersecting), { threshold: 0.15 }).observe(sec);
})();

// Test it against yours: mark each part of a line you run; missing parts show the failure the blueprint predicts.
(() => {
  const list = document.getElementById("test-parts"), out = document.getElementById("test-result");
  if (!list || !out) return;
  const REPO_ = (document.querySelector('meta[name="ff-repo"]') || {}).content || "";
  const KEY = "ff-test", marks = JSON.parse(localStorage.getItem(KEY) || "{}");
  const parts = (window.FF_PARTS || []).filter((p) => p.n !== "00");
  const E = (t) => String(t).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const OPTS = [["has", "Has it"], ["weak", "Weak"], ["none", "Missing"]];
  list.innerHTML = parts.map((p) => `<li data-n="${p.n}"><span class="tp-name"><b>${p.n}</b> ${E(p.name)}<small>${E(p.sub)}</small></span>` +
    `<span class="tp-opts" role="group" aria-label="${E(p.name)}">${OPTS.map(([v, l]) => `<button type="button" data-v="${v}" aria-pressed="${marks[p.n] === v}">${l}</button>`).join("")}</span></li>`).join("");
  const counter = (p) => REPO_ ? `https://github.com/${REPO_}/issues/new?template=counterexample.yml&title=${encodeURIComponent(`Counterexample: runs fine without ${p.name}`)}` : "#contribute";
  function render() {
    const done = parts.filter((p) => marks[p.n]);
    if (!done.length) { out.innerHTML = "<p class=tr-lead>Mark each part to see what the blueprint predicts for your line.</p>"; return; }
    const has = parts.filter((p) => marks[p.n] === "has").length;
    const gaps = parts.filter((p) => marks[p.n] === "none" || marks[p.n] === "weak");
    let h = `<p class=tr-score><b>${has}</b> of 12 present${done.length < 12 ? ` · ${12 - done.length} not marked yet` : ""}</p>`;
    if (!gaps.length && done.length === 12) h += "<p class=tr-lead>All twelve. Either it's a factory, or you're being generous with yourself. Ask someone who runs it.</p>";
    if (gaps.length) {
      h += "<p class=tr-lead>The blueprint predicts:</p><ul class=tr-gaps>" + gaps.map((p) =>
        `<li><b>${p.n} ${E(p.name)}</b>${marks[p.n] === "weak" ? " (weak)" : ""}: ${E(p.miss)} <a href="${counter(p)}" target="_blank" rel="noopener">Runs fine without it? Prove it</a></li>`).join("") + "</ul>";
      h += "<p class=tr-foot>If those failures sound familiar, the matching part in a <a href=\"#patterns\">pattern</a> is the fix. If they don't, you've found a counterexample.</p>";
    }
    out.innerHTML = h;
  }
  list.addEventListener("click", (e) => {
    const b = e.target.closest("button[data-v]"); if (!b) return;
    const n = b.closest("li").dataset.n;
    marks[n] = marks[n] === b.dataset.v ? undefined : b.dataset.v;
    if (!marks[n]) delete marks[n];
    localStorage.setItem(KEY, JSON.stringify(marks));
    b.parentElement.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(marks[n] === x.dataset.v)));
    render();
  });
  const fh = document.getElementById("test-load-freehand");
  if (fh) fh.addEventListener("click", () => {
    // Freehand (github.com/microsoft/FreeHand): one worker with a shell, no preset stations,
    // tools or orchestration; a meter for context, cost and time; no sandbox and no approvals.
    const FH = { "05": "weak", "06": "weak", "07": "none", "10": "has", "12": "weak" };
    Object.keys(marks).forEach((k) => delete marks[k]); Object.assign(marks, FH);
    localStorage.setItem(KEY, JSON.stringify(marks));
    list.querySelectorAll("li").forEach((li) => li.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(marks[li.dataset.n] === x.dataset.v))));
    render();
    list.scrollIntoView({ behavior: "smooth", block: "start" });
  });
  render();
})();
