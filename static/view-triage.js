/* ===========================================================================
   view-triage.js - module 3. The heap drawn as the tree it represents and as
   the array it actually is, side by side.
   =========================================================================== */

CC.register("triage", (() => {

  const W = 900;
  const BOX = { w: 76, h: 38 };
  const ROW = 78;

  let heap = [];
  let focusId = null;
  let walk = null;          /* { steps, at } once a treatment order is shown */

  /* --- drawing ----------------------------------------------------------- */

  function tree() {
    const depth = heap.length ? Math.floor(Math.log2(heap.length)) + 1 : 0;
    const height = Math.max(118, (depth - 1) * ROW + 34 + BOX.h / 2 + 16);
    const plot = CC.svg("svg", {
      class: "heap", viewBox: `0 0 ${W} ${height}`,
      role: "img", "aria-label": "Triage queue as a binary heap",
    });

    const at = (i) => {
      const level = Math.floor(Math.log2(i + 1));
      const slotsOnLevel = 2 ** level;
      const indexOnLevel = i - (slotsOnLevel - 1);
      return [
        ((indexOnLevel + 0.5) / slotsOnLevel) * W,
        level * ROW + 34,
      ];
    };

    const links = CC.svg("g");
    for (let i = 1; i < heap.length; i++) {
      const [cx, cy] = at(i);
      const [px, py] = at(Math.floor((i - 1) / 2));
      links.appendChild(CC.svg("line", {
        class: "link", x1: px, y1: py + BOX.h / 2, x2: cx, y2: cy - BOX.h / 2,
      }));
    }
    plot.appendChild(links);

    heap.forEach((row, i) => {
      const [cx, cy] = at(i);
      const classes = ["node"];
      if (i === 0) classes.push("root");
      if (row.PatientID === focusId) classes.push("focus");

      const g = CC.svg("g", { class: classes.join(" "), transform: `translate(${cx},${cy})`,
                              tabindex: "0" });
      g.appendChild(CC.svg("rect", {
        class: "node-box", x: -BOX.w / 2, y: -BOX.h / 2, width: BOX.w, height: BOX.h,
      }));
      g.appendChild(CC.svg("rect", {
        class: `node-tag u${row.UrgencyLevel}-tag`,
        x: -BOX.w / 2 + 1.2, y: -BOX.h / 2 + 1.2, width: 3, height: BOX.h - 2.4, rx: 1.5,
      }));
      g.appendChild(CC.svg("text", { class: "node-id", x: 2, y: -2,
                                     text: row.Name.length > 9
                                       ? row.Name.slice(0, 8) + "\u2026" : row.Name }));
      g.appendChild(CC.svg("text", { class: "node-pr", x: 2, y: 11,
                                     text: row.Priority.toFixed(1) }));
      g.appendChild(CC.svg("text", { class: "slot", x: 0, y: -BOX.h / 2 - 6,
                                     text: String(row.slot) }));

      const detail = `<b>${row.Name}</b><code>id ${row.PatientID}`
        + `<br>urgency ${row.UrgencyLevel}, ${row.TreatmentTime} minutes`
        + `<br>priority (6 &minus; ${row.UrgencyLevel}) + 1000 &divide; ${row.TreatmentTime}`
        + ` = ${row.Priority.toFixed(3)}`
        + `<br>slot ${row.slot}`
        + (row.parent === null ? ", the root" : `, child of slot ${row.parent}`)
        + `</code>`;
      g.addEventListener("pointerenter", (ev) => CC.tip.show(ev, detail));
      g.addEventListener("pointermove", (ev) => CC.tip.move(ev));
      g.addEventListener("pointerleave", () => CC.tip.hide());
      g.addEventListener("click", () => {
        CC.$("up-id").value = row.PatientID;
        CC.$("up-urgency").value = row.UrgencyLevel;
        CC.$("up-time").value = row.TreatmentTime;
      });
      plot.appendChild(g);
    });

    return plot;
  }

  function strip() {
    const host = CC.el("div", { class: "array-strip" });
    heap.forEach((row) => {
      host.appendChild(CC.el("div", {
        class: `cell t${row.UrgencyLevel}` + (row.slot === 0 ? " root" : ""),
      }, [
        CC.el("span", { class: "i", text: String(row.slot) }),
        CC.el("span", { class: "v", text: String(row.PatientID) }),
        CC.el("span", { class: "p", text: row.Priority.toFixed(1) }),
      ]));
    });
    return host;
  }

  function render() {
    CC.readouts("triage-readouts", [
      { label: "In the queue", value: CC.num(heap.length) },
      { label: "Tree levels", value: CC.num(heap.length ? Math.floor(Math.log2(heap.length)) + 1 : 0) },
      { label: "Next patient", value: heap.length ? heap[0].Name : "—" },
      {
        label: "Top priority",
        value: heap.length ? heap[0].Priority.toFixed(1) : "—",
      },
    ]);

    const area = CC.$("heap-area");
    CC.clear(area);

    if (!heap.length) {
      area.appendChild(CC.el("div", { class: "empty" }, [
        CC.el("b", { text: "The queue is empty" }),
        "Load the queue from the registry, or add one patient by ID.",
      ]));
      return;
    }

    area.appendChild(CC.el("div", { class: "heap-wrap" }, [tree()]));
    area.appendChild(strip());
    area.appendChild(CC.el("p", { class: "hint",
      text: "The number above each box is its slot in the array. "
          + "The array is not in sorted order; the heap only promises the "
          + "highest priority sits in slot 0." }));
  }

  /* --- treatment order --------------------------------------------------- */

  function renderWalk() {
    const host = CC.$("order-area");
    CC.clear(host);
    if (!walk) return;

    const stepper = CC.el("div", { class: "stepper" }, [
      CC.el("button", {
        text: "Previous", disabled: walk.at <= 0,
        onclick: () => { walk.at = Math.max(0, walk.at - 1); renderWalk(); },
      }),
      CC.el("button", {
        text: "Next", disabled: walk.at >= walk.steps.length,
        onclick: () => { walk.at = Math.min(walk.steps.length, walk.at + 1); renderWalk(); },
      }),
      CC.el("button", {
        text: "Show all", disabled: walk.at >= walk.steps.length,
        onclick: () => { walk.at = walk.steps.length; renderWalk(); },
      }),
      CC.el("span", { class: "at",
        text: `${walk.at} of ${walk.steps.length} treated` }),
    ]);

    const list = CC.el("ol", { class: "order" });
    walk.steps.forEach((step, i) => {
      const cls = i < walk.at ? "done" : (i === walk.at ? "now" : "");
      list.appendChild(CC.el("li", { class: cls }, [
        CC.el("b", { text: String(i + 1) }),
        CC.el("span", { class: "who",
          text: `${step.taken.Name}, id ${step.taken.PatientID}` }),
        CC.el("span", { class: "meta",
          text: `urgency ${step.taken.UrgencyLevel} · ${step.taken.TreatmentTime} min `
              + `· priority ${step.taken.Priority.toFixed(2)}` }),
      ]));
    });

    host.appendChild(CC.el("section", { class: "strip" }, [
      CC.el("h2", { text: "Treatment order" }),
      stepper,
      list,
      CC.el("p", { class: "hint",
        text: "Worked out on a copy of the heap, so the live queue above has not moved." }),
    ]));
  }

  /* --- actions ----------------------------------------------------------- */

  async function refresh() {
    const data = await CC.call("triage/state");
    heap = data.heap;
    render();
  }

  function adopt(data, message, sayId) {
    heap = data.heap;
    focusId = data.focus || null;
    walk = null;
    CC.clear(CC.$("order-area"));
    render();
    if (sayId) CC.say(sayId, message || data.message);
  }

  async function init() {
    CC.wire("btn-build", "say-build", async () => {
      const data = await CC.call("triage/build");
      CC.trace("module3_max_heap.insert", data.trace);
      adopt(data, null, "say-build");
      if (data.skipped && data.skipped.length) {
        const names = data.skipped.map((s) => `${s.Name} (${s.status})`).join(", ");
        CC.say("say-build", `${data.message} Left out: ${names}.`);
      }
    });

    CC.wire("btn-clear", "say-build", async () => {
      adopt(await CC.call("triage/clear"), null, "say-build");
    });

    CC.wire("btn-queue", "say-queue", async () => {
      const data = await CC.call("triage/insert", {
        PatientID: CC.$("q-id").value, TreatmentTime: CC.$("q-time").value,
      });
      CC.trace("module3_max_heap.insert", data.trace);
      adopt(data, null, "say-queue");
      CC.$("q-id").value = String(Number(CC.$("q-id").value) + 1);
    });

    CC.wire("btn-update", "say-update", async () => {
      const data = await CC.call("triage/update", {
        PatientID: CC.$("up-id").value,
        UrgencyLevel: CC.$("up-urgency").value,
        TreatmentTime: CC.$("up-time").value,
      });
      CC.trace("module3 reassessment, through module2_HashTable", data.trace);
      adopt(data, null, "say-update");
      if (data.registry) CC.registryRender(data.registry);
    });

    CC.wire("btn-extract", "say-treat", async () => {
      const data = await CC.call("triage/extract");
      CC.trace("module3_max_heap.priority_extraction", data.trace);
      adopt(data, null, "say-treat");
    });

    CC.wire("btn-walk", "say-treat", async () => {
      const data = await CC.call("triage/walkthrough");
      CC.trace("module3_max_heap.priority_extraction", data.trace);
      walk = { steps: data.steps, at: 0 };
      renderWalk();
      CC.say("say-treat", data.message);
    });

    await refresh();
  }

  return { init, refresh, enter: render };
})());
