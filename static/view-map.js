/* ===========================================================================
   view-map.js - module 1. Draws the departments and corridors as a plan, and
   shows what BFS, DFS and Dijkstra found.
   =========================================================================== */

CC.register("map", (() => {

  const VB = { w: 900, h: 460, pad: 74 };
  const BOX_H = 26;

  let state = { nodes: [], edges: [], adjacency: [] };
  let route = [];                 /* department names on the current route */
  let levels = null;              /* BFS result, or null */
  let frame = { scale: 40, ox: 0, oy: 0 };
  const edgeParts = [];           /* for live updates while dragging */
  const nodeParts = new Map();

  /* --- geometry ---------------------------------------------------------- */

  function boxWidth(label) {
    return Math.max(58, Math.round(label.length * 6.1) + 22);
  }

  function measure() {
    if (!state.nodes.length) { frame = { scale: 40, ox: VB.w / 2, oy: VB.h / 2 }; return; }
    const xs = state.nodes.map((n) => n.x);
    const ys = state.nodes.map((n) => n.y);
    const minX = Math.min(...xs), maxX = Math.max(...xs);
    const minY = Math.min(...ys), maxY = Math.max(...ys);
    const spanX = Math.max(1, maxX - minX);
    const spanY = Math.max(1, maxY - minY);
    const scale = Math.min((VB.w - VB.pad * 2) / spanX, (VB.h - VB.pad * 2) / spanY);
    frame = {
      scale,
      ox: VB.w / 2 - ((minX + maxX) / 2) * scale,
      oy: VB.h / 2 + ((minY + maxY) / 2) * scale,
    };
  }

  const toScreen = (x, y) => [frame.ox + x * frame.scale, frame.oy - y * frame.scale];
  const toGraph = (sx, sy) => [(sx - frame.ox) / frame.scale, (frame.oy - sy) / frame.scale];

  function nodeAt(name) { return state.nodes.find((n) => n.name === name); }

  /* Where a corridor should stop so it meets the edge of a department box
     rather than disappearing under it. */
  function trim(from, to) {
    const [x1, y1] = toScreen(from.x, from.y);
    const [x2, y2] = toScreen(to.x, to.y);
    const dx = x2 - x1, dy = y2 - y1;
    const len = Math.hypot(dx, dy) || 1;
    const clip = (node, ux, uy) => {
      const hw = boxWidth(node.label) / 2 + 2;
      const hh = BOX_H / 2 + 2;
      const tx = ux ? hw / Math.abs(ux) : Infinity;
      const ty = uy ? hh / Math.abs(uy) : Infinity;
      return Math.min(tx, ty);
    };
    const ux = dx / len, uy = dy / len;
    const a = clip(from, ux, uy);
    const b = clip(to, ux, uy);
    return [x1 + ux * a, y1 + uy * a, x2 - ux * b, y2 - uy * b];
  }

  /* --- drawing ----------------------------------------------------------- */

  function render() {
    const plan = CC.$("plan");
    CC.clear(plan);
    edgeParts.length = 0;
    nodeParts.clear();
    measure();

    /* faint plan grid, drawn on the same whole-number coordinates the
       departments are positioned on */
    const grid = CC.svg("g", { "aria-hidden": "true" });
    const [gx0, gy0] = toGraph(0, 0);
    const [gx1, gy1] = toGraph(VB.w, VB.h);
    for (let gx = Math.ceil(Math.min(gx0, gx1)); gx <= Math.floor(Math.max(gx0, gx1)); gx++) {
      const [sx] = toScreen(gx, 0);
      grid.appendChild(CC.svg("line", { class: "grid-line", x1: sx, y1: 0, x2: sx, y2: VB.h }));
    }
    for (let gy = Math.ceil(Math.min(gy0, gy1)); gy <= Math.floor(Math.max(gy0, gy1)); gy++) {
      const [, sy] = toScreen(0, gy);
      grid.appendChild(CC.svg("line", { class: "grid-line", x1: 0, y1: sy, x2: VB.w, y2: sy }));
    }
    plan.appendChild(grid);

    /* corridors */
    const onRoute = new Set();
    for (let i = 0; i < route.length - 1; i++) {
      onRoute.add([route[i], route[i + 1]].sort().join("\u0000"));
    }

    const corridors = CC.svg("g");
    const tolls = CC.svg("g");     /* kept above the route so the times stay readable */
    for (const edge of state.edges) {
      const from = nodeAt(edge.u), to = nodeAt(edge.v);
      if (!from || !to) continue;
      const [x1, y1, x2, y2] = trim(from, to);
      const key = [edge.u, edge.v].sort().join("\u0000");
      const line = CC.svg("line", {
        class: "corridor" + (onRoute.has(key) ? " on-route" : ""),
        x1, y1, x2, y2,
      });
      const hit = CC.svg("line", { class: "corridor-hit", x1, y1, x2, y2 });
      const label = `${from.label} to ${to.label}`;
      hit.addEventListener("pointerenter", (ev) =>
        CC.tip.show(ev, `<b>${label}</b><code>${edge.w} minutes on foot</code>`));
      hit.addEventListener("pointermove", (ev) => CC.tip.move(ev));
      hit.addEventListener("pointerleave", () => CC.tip.hide());

      const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
      const text = String(edge.w);
      const plateW = 11 + text.length * 6;
      const plate = CC.svg("rect", {
        class: "toll-plate", x: mx - plateW / 2, y: my - 7.5, width: plateW, height: 15, rx: 2,
      });
      const toll = CC.svg("text", { class: "toll", x: mx, y: my, text });

      corridors.appendChild(line);
      tolls.appendChild(plate);
      tolls.appendChild(toll);
      corridors.appendChild(hit);
      edgeParts.push({ edge, line, hit, plate, toll, plateW });
    }
    plan.appendChild(corridors);

    /* the route, drawn over the corridors */
    if (route.length > 1) {
      const points = route.map((name) => {
        const node = nodeAt(name);
        return node ? toScreen(node.x, node.y).join(",") : null;
      }).filter(Boolean).join(" ");
      const line = CC.svg("polyline", { class: "route-draw", points });
      plan.appendChild(line);
      const length = line.getTotalLength ? line.getTotalLength() : 0;
      if (length) {
        line.style.setProperty("--len", length);
        line.classList.add("animate");
      }
    }

    plan.appendChild(tolls);

    /* departments */
    const stops = new Map(route.map((name, i) => [name, i + 1]));
    const depth = levels ? levels.length : 0;
    const levelOf = new Map();
    if (levels) {
      levels.forEach((row, i) => row.forEach((n) => levelOf.set(n.name, i)));
    }

    const group = CC.svg("g");
    for (const node of state.nodes) {
      const [sx, sy] = toScreen(node.x, node.y);
      const w = boxWidth(node.label);
      const classes = ["dept"];
      if (!node.degree) classes.push("isolated");
      if (stops.has(node.name)) classes.push("on-route");
      if (route.length && (node.name === route[0] || node.name === route[route.length - 1])) {
        classes.push("is-end");
      }

      const box = CC.svg("rect", {
        class: "dept-box", x: -w / 2, y: -BOX_H / 2, width: w, height: BOX_H,
      });

      /* BFS levels use one hue getting darker with distance */
      if (levels && levelOf.has(node.name)) {
        const step = depth > 1 ? levelOf.get(node.name) / (depth - 1) : 0;
        box.setAttribute("fill", "var(--accent)");
        box.setAttribute("fill-opacity", (0.1 + step * 0.42).toFixed(3));
      }

      const g = CC.svg("g", { class: classes.join(" "), transform: `translate(${sx},${sy})`,
                              tabindex: "0", role: "button" });
      g.appendChild(box);
      g.appendChild(CC.svg("text", { class: "dept-name", x: 0, y: 1, text: node.label }));

      if (stops.has(node.name)) {
        g.appendChild(CC.svg("circle", { class: "stop-pin", cx: w / 2 - 1, cy: -BOX_H / 2 + 1, r: 7.5 }));
        g.appendChild(CC.svg("text", { class: "stop-num", x: w / 2 - 1, y: -BOX_H / 2 + 1.5,
                                       text: String(stops.get(node.name)) }));
      }

      const detail = levels && levelOf.has(node.name)
        ? `<code>level ${levelOf.get(node.name)} from the start</code>`
        : `<code>${node.degree} corridor${node.degree === 1 ? "" : "s"}</code>`;
      g.addEventListener("pointerenter", (ev) => CC.tip.show(ev, `<b>${node.label}</b>${detail}`));
      g.addEventListener("pointermove", (ev) => CC.tip.move(ev));
      g.addEventListener("pointerleave", () => CC.tip.hide());

      attachDrag(g, node);
      group.appendChild(g);
      nodeParts.set(node.name, { g, box, width: w });
    }
    plan.appendChild(group);

    paintReadouts();
  }

  /* --- dragging ---------------------------------------------------------- */

  function attachDrag(group, node) {
    group.addEventListener("pointerdown", (event) => {
      if (event.button !== 0) return;
      event.preventDefault();
      const plan = CC.$("plan");
      const start = planPoint(plan, event);
      const origin = { x: node.x, y: node.y };
      group.classList.add("dragging");
      group.setPointerCapture(event.pointerId);
      CC.tip.hide();

      const move = (ev) => {
        const now = planPoint(plan, ev);
        node.x = origin.x + (now[0] - start[0]) / frame.scale;
        node.y = origin.y - (now[1] - start[1]) / frame.scale;
        nudge(node);
      };

      const up = async () => {
        group.classList.remove("dragging");
        group.removeEventListener("pointermove", move);
        group.removeEventListener("pointerup", up);
        group.removeEventListener("pointercancel", up);
        node.x = Math.round(node.x * 4) / 4;
        node.y = Math.round(node.y * 4) / 4;
        render();
        try {
          await CC.call("graph/move_department", { name: node.name, x: node.x, y: node.y });
        } catch (err) {
          CC.say("say-dept", err.message, true);
        }
      };

      group.addEventListener("pointermove", move);
      group.addEventListener("pointerup", up);
      group.addEventListener("pointercancel", up);
    });
  }

  function planPoint(plan, event) {
    const ctm = plan.getScreenCTM();
    if (!ctm) return [0, 0];
    const point = plan.createSVGPoint();
    point.x = event.clientX;
    point.y = event.clientY;
    const local = point.matrixTransform(ctm.inverse());
    return [local.x, local.y];
  }

  /* Moves one department and the corridors touching it, without redrawing
     everything on every pointer event. */
  function nudge(node) {
    const part = nodeParts.get(node.name);
    if (part) {
      const [sx, sy] = toScreen(node.x, node.y);
      part.g.setAttribute("transform", `translate(${sx},${sy})`);
    }
    for (const item of edgeParts) {
      if (item.edge.u !== node.name && item.edge.v !== node.name) continue;
      const from = nodeAt(item.edge.u), to = nodeAt(item.edge.v);
      const [x1, y1, x2, y2] = trim(from, to);
      for (const line of [item.line, item.hit]) {
        line.setAttribute("x1", x1); line.setAttribute("y1", y1);
        line.setAttribute("x2", x2); line.setAttribute("y2", y2);
      }
      const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
      item.plate.setAttribute("x", mx - item.plateW / 2);
      item.plate.setAttribute("y", my - 7.5);
      item.toll.setAttribute("x", mx);
      item.toll.setAttribute("y", my);
    }
    const line = CC.$("plan").querySelector(".route-draw");
    if (line && route.length > 1) {
      line.classList.remove("animate");
      line.setAttribute("points", route.map((name) => {
        const n = nodeAt(name);
        return n ? toScreen(n.x, n.y).join(",") : null;
      }).filter(Boolean).join(" "));
    }
  }

  /* --- readouts and result strips ---------------------------------------- */

  function paintReadouts() {
    const isolated = state.nodes.filter((n) => !n.degree).length;
    CC.readouts("map-readouts", [
      { label: "Departments", value: CC.num(state.nodes.length) },
      { label: "Corridors", value: CC.num(state.edges.length) },
      { label: "No corridors", value: CC.num(isolated) },
      {
        label: "Current route",
        value: route.length > 1 ? CC.num(routeMinutes) : "—",
        unit: route.length > 1 ? "min" : "",
      },
    ]);
  }

  let routeMinutes = 0;

  function showStops(data) {
    const host = CC.$("map-result");
    CC.clear(host);
    const list = CC.el("ol", { class: "stops" });
    data.labels.forEach((label, i) => {
      if (i) {
        const leg = legMinutes(data.path[i - 1], data.path[i]);
        list.appendChild(CC.el("li", { class: "gap" }, [`${leg} min`]));
      }
      list.appendChild(CC.el("li", {}, [CC.el("b", { text: String(i + 1) }), label]));
    });
    host.appendChild(CC.el("section", { class: "strip" }, [
      CC.el("h2", { text: `Route, ${data.total} minutes end to end` }),
      list,
    ]));
  }

  function legMinutes(a, b) {
    const edge = state.edges.find(
      (e) => (e.u === a && e.v === b) || (e.u === b && e.v === a));
    return edge ? edge.w : "?";
  }

  function showLevels(data) {
    const host = CC.$("map-result");
    CC.clear(host);
    const list = CC.el("dl", { class: "levels" });
    data.levels.forEach((row, i) => {
      list.appendChild(CC.el("div", {}, [
        CC.el("dt", { text: i === 0 ? "start" : `${i} away` }),
        CC.el("dd", {}, [
          CC.el("ul", { class: "chiplist" },
            row.map((n) => CC.el("li", { class: "chip", text: n.label }))),
        ]),
      ]));
    });
    const parts = [CC.el("h2", { text: "Departments by walking distance in corridors" }), list];
    if (data.unreachable) {
      parts.push(CC.el("p", { class: "hint",
        text: `${data.unreachable} department${data.unreachable === 1 ? "" : "s"} cannot be reached at all.` }));
    }
    host.appendChild(CC.el("section", { class: "strip" }, parts));
  }

  function showCycles(data) {
    const host = CC.$("map-result");
    CC.clear(host);
    if (!data.cycles.length) {
      host.appendChild(CC.el("section", { class: "strip" }, [
        CC.el("h2", { text: "Corridor loops" }),
        CC.el("div", { class: "empty" }, [
          CC.el("b", { text: "No loops" }),
          "Every corridor is the only way between the departments it joins.",
        ]),
      ]));
      return;
    }
    const list = CC.el("ol", { class: "loops" });
    data.cycles.forEach((cycle, i) => {
      list.appendChild(CC.el("li", {}, [
        CC.el("b", { text: `loop ${i + 1}` }),
        CC.el("span", { text: cycle.map((n) => n.label).join(" → ") }),
      ]));
    });
    host.appendChild(CC.el("section", { class: "strip" }, [
      CC.el("h2", { text: "Corridor loops, so a blocked corridor still leaves a way round" }),
      list,
    ]));
  }

  /* --- selects ----------------------------------------------------------- */

  function refreshSelects() {
    const options = state.nodes
      .slice()
      .sort((a, b) => a.label.localeCompare(b.label))
      .map((n) => ({ value: n.name, label: n.label }));
    const keep = {
      "route-from": "operatingtheatre",
      "route-to": "laboratories",
      "bfs-start": "emergency",
      "cor-u": "emergency",
      "cor-v": "icu",
    };
    for (const id of Object.keys(keep)) {
      const node = CC.$(id);
      const previous = node.value || keep[id];
      CC.fillSelect(node, options, previous);
    }
  }

  /* --- actions ----------------------------------------------------------- */

  function adopt(data) {
    state = { nodes: data.nodes, edges: data.edges, adjacency: data.adjacency };
    refreshSelects();
    render();
  }

  async function init() {
    CC.wire("btn-route", "say-route", async () => {
      const data = await CC.call("graph/route", {
        start: CC.$("route-from").value, end: CC.$("route-to").value,
      });
      CC.trace("module1.Graph.dijkstra", data.trace);
      route = data.reachable ? data.path : [];
      routeMinutes = data.total || 0;
      levels = null;
      render();
      CC.say("say-route", data.message, !data.reachable);
      if (data.reachable) showStops(data); else CC.clear(CC.$("map-result"));
    });

    CC.wire("btn-bfs", "say-inspect", async () => {
      const data = await CC.call("graph/bfs", { start: CC.$("bfs-start").value });
      CC.trace("module1.Graph.bfs", data.trace);
      levels = data.levels;
      route = [];
      render();
      CC.say("say-inspect", data.message);
      showLevels(data);
    });

    CC.wire("btn-dfs", "say-inspect", async () => {
      const data = await CC.call("graph/dfs");
      CC.trace("module1.Graph.dfs_cycle", data.trace);
      levels = null;
      render();
      CC.say("say-inspect", data.message);
      showCycles(data);
    });

    CC.wire("btn-adj", "say-inspect", async () => {
      const data = await CC.call("graph/adjacency");
      CC.trace("module1.Graph.display", data.trace);
      CC.say("say-inspect", "Adjacency list printed in the trace below.");
    });

    CC.wire("btn-add-dept", "say-dept", async () => {
      const data = await CC.call("graph/add_department", {
        name: CC.$("dept-name").value,
        x: CC.$("dept-x").value,
        y: CC.$("dept-y").value,
      });
      CC.trace("module1.Graph.add_node", data.trace);
      levels = null;
      adopt(data);
      CC.say("say-dept", data.message);
      CC.$("dept-name").value = "";
    });

    CC.wire("btn-add-cor", "say-cor", async () => {
      const data = await CC.call("graph/add_corridor", {
        u: CC.$("cor-u").value, v: CC.$("cor-v").value, w: CC.$("cor-w").value,
      });
      CC.trace("module1.Graph.add_edge", data.trace);
      levels = null;
      adopt(data);
      CC.say("say-cor", data.message);
    });

    CC.wire("btn-reset-map", "say-dept", async () => {
      const data = await CC.call("graph/reset");
      CC.trace("module1.Graph.add_edge", data.trace);
      route = []; levels = null;
      adopt(data);
      CC.clear(CC.$("map-result"));
      CC.say("say-dept", data.message);
      CC.say("say-route", "");
      CC.say("say-inspect", "");
      CC.say("say-cor", "");
    });

    adopt(await CC.call("graph/state"));
  }

  return { init, enter() { if (state.nodes.length) render(); } };
})());
