/* ===========================================================================
   view-registry.js - module 2. The hash table drawn bucket by bucket, so a
   collision is something you can see rather than something you read about.
   =========================================================================== */

CC.register("registry", (() => {

  const THRESHOLD = 0.6;          /* the load factor module 2 resizes at */
  let focusBucket = null;
  let lastState = null;

  const URGENCY = {
    1: "critical", 2: "urgent", 3: "standard", 4: "improving", 5: "recovering",
  };

  /* --- drawing ----------------------------------------------------------- */

  function meter(data) {
    const host = CC.$("load-meter");
    CC.clear(host);
    const over = data.load > THRESHOLD;
    host.appendChild(CC.el("div", { class: "meter-head" }, [
      "Load factor ",
      CC.el("b", { text: data.load.toFixed(3) }),
      CC.el("span", { text: `${data.count} patients in ${data.size} buckets` }),
    ]));
    const track = CC.el("div", { class: "meter-track" }, [
      CC.el("div", {
        class: "meter-fill" + (over ? " over" : ""),
        style: `width:${Math.min(100, data.load * 100).toFixed(1)}%`,
      }),
      CC.el("div", { class: "meter-mark", style: `left:${THRESHOLD * 100}%` }),
    ]);
    host.appendChild(track);
    host.appendChild(CC.el("p", { class: "meter-legend",
      text: `the mark at ${THRESHOLD} is where module 2 doubles the table` }));
  }

  function buckets(data) {
    const host = CC.$("buckets");
    CC.clear(host);
    for (const bucket of data.buckets) {
      const empty = bucket.patients.length === 0;
      const classes = ["bucket"];
      if (empty) classes.push("is-empty");
      if (bucket.index === focusBucket) classes.push("is-focus");

      const head = CC.el("h3", {}, [
        `bucket ${bucket.index}`,
        bucket.patients.length > 1
          ? CC.el("em", { text: `chain of ${bucket.patients.length}` })
          : null,
      ]);

      const cell = CC.el("div", { class: classes.join(" ") }, [head]);
      for (const p of bucket.patients) {
        const rec = CC.el("div", { class: `rec u${p.UrgencyLevel}`, tabindex: "0" }, [
          CC.el("span", { class: "id", text: String(p.PatientID) }),
          CC.el("span", { class: "nm", text: p.Name }),
          CC.el("span", { class: "ur", text: String(p.UrgencyLevel) }),
        ]);
        const detail = `<b>${p.Name}</b><code>id ${p.PatientID} &#183; age ${p.Age}`
          + `<br>${p.Department} &#183; ${p.TreatmentStatus}`
          + `<br>urgency ${p.UrgencyLevel}, ${URGENCY[p.UrgencyLevel] || ""}`
          + `<br>${p.PatientID} mod ${data.size} = ${bucket.index}</code>`;
        rec.addEventListener("pointerenter", (ev) => CC.tip.show(ev, detail));
        rec.addEventListener("pointermove", (ev) => CC.tip.move(ev));
        rec.addEventListener("pointerleave", () => CC.tip.hide());
        rec.addEventListener("click", () => {
          CC.$("find-id").value = p.PatientID;
          CC.$("chg-id").value = p.PatientID;
        });
        cell.appendChild(rec);
      }
      host.appendChild(cell);
    }
  }

  function render(data) {
    lastState = data;
    meter(data);
    CC.readouts("registry-readouts", [
      { label: "Patients", value: CC.num(data.count) },
      { label: "Buckets", value: CC.num(data.size) },
      { label: "Buckets in use", value: CC.num(data.buckets_used) },
      { label: "Longest chain", value: CC.num(data.longest_chain) },
      { label: "Collisions", value: CC.num(data.collisions) },
    ]);
    buckets(data);
  }

  function card(patient) {
    const host = CC.$("find-card");
    CC.clear(host);
    if (!patient) return;
    host.appendChild(CC.el("div", { class: "card" }, [
      CC.el("h3", { text: patient.Name }),
      CC.el("dl", {}, [
        CC.el("dt", { text: "ID" }), CC.el("dd", { text: String(patient.PatientID) }),
        CC.el("dt", { text: "Age" }), CC.el("dd", { text: String(patient.Age) }),
        CC.el("dt", { text: "Department" }), CC.el("dd", { text: patient.Department }),
        CC.el("dt", { text: "Urgency" }),
        CC.el("dd", { text: `${patient.UrgencyLevel}, ${URGENCY[patient.UrgencyLevel] || ""}` }),
        CC.el("dt", { text: "Status" }), CC.el("dd", { text: patient.TreatmentStatus }),
      ]),
    ]));
  }

  /* --- actions ----------------------------------------------------------- */

  async function refresh() {
    render(await CC.call("registry/state"));
  }

  async function init() {
    CC.wire("btn-find", "say-find", async () => {
      const data = await CC.call("registry/search", { PatientID: CC.$("find-id").value });
      CC.trace("module2_HashTable.search", data.trace);
      focusBucket = data.found ? data.bucket : null;
      await refresh();
      card(data.patient);
      CC.say("say-find", data.found
        ? `${data.message} Took ${data.microseconds} microseconds.`
        : data.message, !data.found);
    });

    CC.wire("btn-admit", "say-admit", async () => {
      const data = await CC.call("registry/insert", {
        PatientID: CC.$("new-id").value,
        Name: CC.$("new-name").value,
        Age: CC.$("new-age").value,
        Department: CC.$("new-dept").value,
        UrgencyLevel: CC.$("new-urgency").value,
        TreatmentStatus: CC.$("new-status").value,
      });
      CC.trace("module2_HashTable.insert", data.trace);
      focusBucket = data.focus_bucket;
      render(data);
      CC.say("say-admit", data.message);
      CC.$("new-name").value = "";
      CC.$("new-id").value = String(Number(CC.$("new-id").value) + 1);
    });

    CC.wire("btn-status", "say-change", async () => {
      const data = await CC.call("registry/update_status", {
        PatientID: CC.$("chg-id").value,
        TreatmentStatus: CC.$("chg-status").value,
      });
      CC.trace("module2_Patient.update_TreatmentStatus", data.trace);
      focusBucket = data.focus_bucket;
      render(data);
      CC.say("say-change", data.message);
      await CC.refreshTriage();
    });

    CC.wire("btn-remove", "say-change", async () => {
      const data = await CC.call("registry/delete", { PatientID: CC.$("chg-id").value });
      CC.trace("module2_HashTable.delete", data.trace);
      focusBucket = data.focus_bucket;
      render(data);
      card(null);
      CC.say("say-change", data.message);
      await CC.refreshTriage();
    });

    CC.wire("btn-export", "say-export", async () => {
      const data = await CC.call("registry/export");
      CC.trace("module2_read_csv.save_csv", data.trace);
      const blob = new Blob([data.csv], { type: "text/csv" });
      const url = URL.createObjectURL(blob);
      const link = CC.el("a", { href: url, download: data.filename });
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 2000);
      CC.say("say-export", data.message);
    });

    CC.wire("btn-reload", "say-export", async () => {
      const data = await CC.call("registry/reload");
      CC.trace("module2_read_csv.read_csv", data.trace);
      focusBucket = null;
      render(data);
      card(null);
      CC.say("say-export", data.message);
      await CC.refreshTriage();
    });

    await refresh();
  }

  return { init, render, refresh, enter() { if (lastState) render(lastState); } };
})());
