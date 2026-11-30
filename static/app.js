/* ===========================================================================
   app.js - the shell: talking to the Python modules, switching views, and the
   trace strip that shows whatever the modules printed.
   =========================================================================== */

const CC = (() => {

  const views = {};          /* filled in by the four view files */
  let current = "map";

  /* --- talking to api.py ------------------------------------------------- */

  async function call(action, body) {
    let res;
    try {
      res = await fetch("/api/" + action, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body || {}),
      });
    } catch (err) {
      throw new Error("Lost contact with the server. Is app.py still running?");
    }
    let data;
    try {
      data = await res.json();
    } catch (err) {
      throw new Error("The server sent something unreadable.");
    }
    if (data.ok === false) throw new Error(data.error || "That did not work.");
    return data;
  }

  /* --- small helpers ----------------------------------------------------- */

  const $ = (id) => document.getElementById(id);

  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (v === null || v === undefined || v === false) continue;
        if (k === "class") node.className = v;
        else if (k === "text") node.textContent = v;
        else if (k === "html") node.innerHTML = v;
        else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
        else node.setAttribute(k, v);
      }
    }
    for (const child of [].concat(children || [])) {
      if (child === null || child === undefined || child === false) continue;
      node.appendChild(typeof child === "string" ? document.createTextNode(child) : child);
    }
    return node;
  }

  function svg(tag, attrs, children) {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (v === null || v === undefined || v === false) continue;
        if (k === "text") node.textContent = v;
        else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
        else node.setAttribute(k, v);
      }
    }
    for (const child of [].concat(children || [])) {
      if (child === null || child === undefined || child === false) continue;
      node.appendChild(typeof child === "string" ? document.createTextNode(child) : child);
    }
    return node;
  }

  function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); }

  function say(id, message, bad) {
    const node = $(id);
    if (!node) return;
    node.textContent = message || "";
    node.classList.toggle("bad", !!bad);
  }

  function readouts(id, items) {
    const host = $(id);
    clear(host);
    for (const item of items) {
      host.appendChild(el("div", { class: "readout" }, [
        el("dt", { text: item.label }),
        el("dd", {}, [
          document.createTextNode(item.value),
          item.unit ? el("small", { text: " " + item.unit }) : null,
        ]),
      ]));
    }
  }

  function num(value, digits) {
    if (value === null || value === undefined) return "—";
    return value.toLocaleString(undefined, {
      minimumFractionDigits: digits || 0,
      maximumFractionDigits: digits || 0,
    });
  }

  /* Seconds shown at a scale a reader can compare: ms above 1ms, else us. */
  function duration(seconds) {
    if (seconds === null || seconds === undefined) return { text: "—", unit: "" };
    if (seconds >= 1) return { text: seconds.toFixed(2), unit: "s" };
    if (seconds >= 0.001) return { text: (seconds * 1000).toFixed(2), unit: "ms" };
    return { text: (seconds * 1e6).toFixed(0), unit: "µs" };
  }

  function fillSelect(node, options, keep) {
    const previous = keep === undefined ? node.value : keep;
    clear(node);
    for (const opt of options) {
      node.appendChild(el("option", { value: opt.value, text: opt.label }));
    }
    if (previous && options.some((o) => o.value === previous)) node.value = previous;
  }

  /* --- trace strip ------------------------------------------------------- */

  function trace(source, text) {
    $("trace-src").textContent = source || "";
    $("trace-body").textContent = text || "";
    $("trace-body").scrollTop = 0;
  }

  function setTraceOpen(open) {
    const host = $("trace");
    host.dataset.open = open ? "true" : "false";
    $("trace-toggle").setAttribute("aria-expanded", open ? "true" : "false");
    $("trace-toggle").querySelector(".caret").textContent = open ? "−" : "+";
  }

  /* --- shared tooltip ---------------------------------------------------- */

  const tip = {
    show(event, html) {
      const node = $("tooltip");
      node.innerHTML = html;
      node.style.display = "block";
      this.move(event);
    },
    move(event) {
      const node = $("tooltip");
      const box = node.getBoundingClientRect();
      let x = event.clientX + 12;
      let y = event.clientY + 12;
      if (x + box.width > window.innerWidth - 8) x = event.clientX - box.width - 12;
      if (y + box.height > window.innerHeight - 8) y = event.clientY - box.height - 12;
      node.style.left = Math.max(8, x) + "px";
      node.style.top = Math.max(8, y) + "px";
    },
    hide() { $("tooltip").style.display = "none"; },
  };

  /* --- wiring ------------------------------------------------------------ */

  /* Runs an action, reports the outcome in one place, and keeps the button
     from being pressed twice while the request is in flight. */
  function wire(buttonId, sayId, run) {
    const button = $(buttonId);
    if (!button) return;
    button.addEventListener("click", async () => {
      button.disabled = true;
      try {
        await run();
      } catch (err) {
        say(sayId, err.message, true);
      } finally {
        button.disabled = false;
      }
    });
  }

  function show(name) {
    current = name;
    for (const tab of document.querySelectorAll(".tab")) {
      tab.setAttribute("aria-selected", String(tab.dataset.view === name));
    }
    for (const view of document.querySelectorAll(".view")) {
      view.classList.toggle("is-active", view.id === "view-" + name);
    }
    if (views[name] && views[name].enter) views[name].enter();
  }

  function register(name, view) { views[name] = view; }

  /* Module 3 reads from module 2's table, so a change in the registry has to
     reach the queue as well. */
  async function refreshTriage() {
    if (views.triage && views.triage.refresh) await views.triage.refresh();
  }

  /* ...and a reassessment in module 3 writes back into module 2's table. */
  function registryRender(data) {
    if (views.registry && views.registry.render) views.registry.render(data);
  }

  async function start() {
    for (const tab of document.querySelectorAll(".tab")) {
      tab.addEventListener("click", () => show(tab.dataset.view));
    }
    $("trace-toggle").addEventListener("click", () => {
      setTraceOpen($("trace").dataset.open !== "true");
    });

    $("reload-all").addEventListener("click", async () => {
      const button = $("reload-all");
      button.disabled = true;
      try {
        const data = await CC.call("registry/reload");
        trace("module2_read_csv.read_csv", data.trace);
        if (views.registry) views.registry.render(data);
        if (views.triage) await views.triage.refresh();
        say("say-export", data.message);
      } catch (err) {
        say("say-export", err.message, true);
      } finally {
        button.disabled = false;
      }
    });

    for (const name of Object.keys(views)) {
      if (views[name].init) await views[name].init();
    }
    show("map");
  }

  return { call, $, el, svg, clear, say, readouts, num, duration, fillSelect,
           trace, tip, wire, register, refreshTriage, registryRender, show, start };
})();
