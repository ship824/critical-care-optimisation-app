/* ===========================================================================
   view-bench.js - module 4. One small chart per data size, each comparing the
   algorithms on the same three data orders, plus the table the numbers came from.
   =========================================================================== */

CC.register("bench", (() => {

  const FACET = { w: 330, h: 196, left: 44, right: 8, top: 10, bottom: 40 };

  let options = { algorithms: [], sizes: [100, 500, 1000, 2000], max_size: 4000 };
  let chosen = ["merge", "quick_left", "quick_median", "quick_random"];
  let last = null;

  /* --- chart ------------------------------------------------------------- */

  function facet(size, rows, orders) {
    const inner = {
      w: FACET.w - FACET.left - FACET.right,
      h: FACET.h - FACET.top - FACET.bottom,
    };
    const timed = rows.filter((r) => r.seconds !== null);
    const peak = Math.max(...timed.map((r) => r.seconds), 1e-9);

    /* a round number just above the slowest bar, so the axis reads cleanly */
    const magnitude = 10 ** Math.floor(Math.log10(peak));
    const top = Math.ceil(peak / magnitude * 2) / 2 * magnitude;

    const plot = CC.svg("svg", {
      viewBox: `0 0 ${FACET.w} ${FACET.h}`, role: "img",
      "aria-label": `Sorting times at ${size} items`,
    });

    const y = (seconds) => FACET.top + inner.h - (seconds / top) * inner.h;

    /* gridlines and axis ticks */
    for (let i = 0; i <= 4; i++) {
      const value = (top / 4) * i;
      const sy = y(value);
      plot.appendChild(CC.svg("line", {
        class: "gridline", x1: FACET.left, y1: sy, x2: FACET.left + inner.w, y2: sy,
      }));
      const shown = CC.duration(value);
      plot.appendChild(CC.svg("text", {
        class: "tick", x: FACET.left - 5, y: sy + 2.5, "text-anchor": "end",
        text: i === 0 ? "0" : shown.text,
      }));
    }
    plot.appendChild(CC.svg("line", {
      class: "axis", x1: FACET.left, y1: FACET.top + inner.h,
      x2: FACET.left + inner.w, y2: FACET.top + inner.h,
    }));

    /* grouped bars: one group per data order, one bar per algorithm */
    const groupW = inner.w / orders.length;
    const barW = Math.max(6, (groupW - 16) / chosen.length - 2);

    orders.forEach((order, gi) => {
      const gx = FACET.left + groupW * gi;
      const slowest = Math.max(
        ...rows.filter((r) => r.order === order && r.seconds !== null)
               .map((r) => r.seconds), 0);

      chosen.forEach((key, si) => {
        const row = rows.find((r) => r.order === order && r.algorithm === key);
        if (!row) return;
        const x = gx + 8 + si * (barW + 2);

        if (row.seconds === null) {
          plot.appendChild(CC.svg("rect", {
            class: "bar failed", x, y: FACET.top + inner.h - 14,
            width: barW, height: 14, rx: 2,
          }));
          return;
        }

        const barH = Math.max(1.5, FACET.top + inner.h - y(row.seconds));
        const bar = CC.svg("rect", {
          class: `bar k${si}`, x, y: y(row.seconds), width: barW, height: barH, rx: 2,
        });
        const shown = CC.duration(row.seconds);
        const detail = `<b>${row.label}${row.pivot ? `, ${row.pivot} pivot` : ""}</b>`
          + `<code>${shown.text} ${shown.unit}`
          + `<br>${CC.num(row.size)} items, ${row.order_label.toLowerCase()}</code>`;
        bar.addEventListener("pointerenter", (ev) => CC.tip.show(ev, detail));
        bar.addEventListener("pointermove", (ev) => CC.tip.move(ev));
        bar.addEventListener("pointerleave", () => CC.tip.hide());
        plot.appendChild(bar);

        /* label only the slowest bar in each group, so the eye has an anchor
           without a number on every mark */
        if (row.seconds === slowest && barH > 12) {
          plot.appendChild(CC.svg("text", {
            class: "tick", x: x + barW / 2, y: y(row.seconds) - 3,
            "text-anchor": "middle", text: shown.text,
          }));
        }
      });

      const label = (rows.find((r) => r.order === order) || {}).order_label || order;
      const words = label.split(" ");
      const lines = words.length > 2 ? [words.slice(0, 2).join(" "), words.slice(2).join(" ")] : [label];
      lines.forEach((line, li) => {
        plot.appendChild(CC.svg("text", {
          class: "grp", x: gx + groupW / 2, y: FACET.top + inner.h + 13 + li * 10, text: line,
        }));
      });
    });

    return plot;
  }

  /* The unit the facet's axis ends up in, worked out the same way the ticks are. */
  function facetUnit(rows) {
    const timed = rows.filter((r) => r.seconds !== null).map((r) => r.seconds);
    const peak = Math.max(...timed, 1e-9);
    const magnitude = 10 ** Math.floor(Math.log10(peak));
    return CC.duration(Math.ceil(peak / magnitude * 2) / 2 * magnitude).unit;
  }

  function legend() {
    const list = CC.el("ul", { class: "legend" });
    chosen.forEach((key) => {
      const spec = options.algorithms.find((a) => a.key === key);
      if (!spec) return;
      list.appendChild(CC.el("li", {}, [
        CC.el("i", {}),
        spec.label,
        spec.pivot ? CC.el("span", { text: spec.pivot + " pivot" }) : null,
      ]));
    });
    return list;
  }

  function table(data) {
    const host = CC.el("table", { class: "data" }, [
      CC.el("caption", { text: `Every run at seed ${data.seed}` }),
      CC.el("thead", {}, [CC.el("tr", {}, [
        CC.el("th", { colspan: "2", text: "Algorithm" }),
        CC.el("th", { text: "Pivot" }),
        CC.el("th", { class: "num", text: "Items" }),
        CC.el("th", { text: "Data order" }),
        CC.el("th", { class: "num", text: "Time" }),
      ])]),
    ]);

    const body = CC.el("tbody");
    const fastestPer = new Map();
    for (const row of data.rows) {
      if (row.seconds === null) continue;
      const key = `${row.size}|${row.order}`;
      if (!fastestPer.has(key) || row.seconds < fastestPer.get(key)) {
        fastestPer.set(key, row.seconds);
      }
    }

    const ordered = data.rows.slice().sort((a, b) =>
      a.size - b.size
      || a.order.localeCompare(b.order)
      || chosen.indexOf(a.algorithm) - chosen.indexOf(b.algorithm));

    for (const row of ordered) {
      const slot = chosen.indexOf(row.algorithm);
      const shown = CC.duration(row.seconds);
      const best = row.seconds !== null
        && row.seconds === fastestPer.get(`${row.size}|${row.order}`);
      body.appendChild(CC.el("tr", { class: best ? "best" : "" }, [
        CC.el("td", { class: "swatch" }, [CC.el("i", { class: "k" + slot })]),
        CC.el("td", { text: row.label }),
        CC.el("td", { text: row.pivot || "—" }),
        CC.el("td", { class: "num", text: CC.num(row.size) }),
        CC.el("td", { text: row.order_label }),
        row.seconds === null
          ? CC.el("td", { class: "num fail", text: row.failed })
          : CC.el("td", { class: "num", text: `${shown.text} ${shown.unit}` }),
      ]));
    }
    host.appendChild(body);
    return host;
  }

  function render(data) {
    last = data;
    const host = CC.$("bench-area");
    CC.clear(host);

    const orders = [...new Set(data.rows.map((r) => r.order))];
    host.appendChild(legend());

    const facets = CC.el("div", { class: "facets" });
    for (const size of data.sizes) {
      const rows = data.rows.filter((r) => r.size === size);
      if (!rows.length) continue;
      facets.appendChild(CC.el("div", { class: "facet" }, [
        CC.el("h3", {}, [
          `${CC.num(size)} items `,
          CC.el("span", { text: "time in " + facetUnit(rows) }),
        ]),
        facet(size, rows, orders),
      ]));
    }
    host.appendChild(facets);

    host.appendChild(CC.el("p", { class: "hint",
      text: "Each chart has its own time axis, because a run at 1000 items takes "
          + "far longer than one at 100. Compare algorithms within a chart; read "
          + "the axis when comparing between them." }));

    const wrong = data.rows.filter((r) => r.seconds !== null && !r.sorted);
    if (wrong.length) {
      host.appendChild(CC.el("p", { class: "say bad",
        text: `${wrong.length} run${wrong.length === 1 ? "" : "s"} did not come back in order.` }));
    }

    host.appendChild(CC.el("section", { class: "strip" }, [table(data)]));
  }

  /* --- controls ---------------------------------------------------------- */

  function buildControls() {
    const sizes = CC.$("bench-sizes");
    CC.clear(sizes);
    options.sizes.forEach((size, i) => {
      const box = CC.el("input", { type: "checkbox", value: String(size), id: "size-" + size });
      if (i < 3) box.checked = true;
      sizes.appendChild(CC.el("label", { for: "size-" + size }, [
        box, `${CC.num(size)} items`,
      ]));
    });

    const algos = CC.$("bench-algos");
    CC.clear(algos);
    options.algorithms.forEach((spec) => {
      const box = CC.el("input", { type: "checkbox", value: spec.key, id: "algo-" + spec.key });
      box.checked = true;
      algos.appendChild(CC.el("label", { for: "algo-" + spec.key }, [
        box, spec.label,
        spec.pivot ? CC.el("span", { text: spec.pivot }) : null,
      ]));
    });
  }

  const picked = (hostId) =>
    [...CC.$(hostId).querySelectorAll("input:checked")].map((b) => b.value);

  async function init() {
    options = await CC.call("benchmark/options");
    buildControls();

    CC.wire("btn-bench", "say-bench", async () => {
      const sizes = picked("bench-sizes").map(Number);
      const algorithms = picked("bench-algos");
      if (!sizes.length) throw new Error("Pick at least one data size.");
      if (!algorithms.length) throw new Error("Pick at least one algorithm.");

      CC.say("say-bench", "Generating data and timing the runs…");
      const data = await CC.call("benchmark/run", {
        seed: CC.$("bench-seed").value, sizes, algorithms,
      });
      chosen = algorithms;
      CC.trace("module4_data.list_data", data.trace);
      render(data);
      CC.say("say-bench", data.message);
    });
  }

  return { init, enter() { if (last) render(last); } };
})());
