"""
api.py - adapter between the assignment modules and the browser interface.

Nothing in engine/ is driven by input() any more. This file holds the live session
state (one graph, one hash table, one heap) and turns each module call into plain
data the interface can render. The modules still print exactly what they always
printed; that output is captured here and shown in the interface as a trace, so the
algorithm's own commentary stays visible instead of being thrown away.
"""

import contextlib
import io
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "engine"))

from module1 import Graph                                    # noqa: E402
from module2_Patient import patient                          # noqa: E402
from module2_HashTable import HashTable                      # noqa: E402
from module2_read_csv import read_csv, save_csv               # noqa: E402
from module3_request_patient import request_patient           # noqa: E402
from module3_max_heap import max_heap                         # noqa: E402
from module4_merge_sort import mergesort                      # noqa: E402
import module4_quick_sort_left as qs_left                     # noqa: E402
import module4_quick_sort_median as qs_median                 # noqa: E402
import module4_quick_sort_random as qs_random                 # noqa: E402
import module4_data                                           # noqa: E402

DATA_DIR = os.path.join(HERE, "data")
PATIENTS_CSV = os.path.join(DATA_DIR, "patients.csv")
OUTPUT_CSV = os.path.join(DATA_DIR, "module2_output.csv")

# A left-pivot quicksort on already-ordered data recurses once per element, which
# overruns Python's default 1000-frame limit well before the data gets interesting.
sys.setrecursionlimit(60000)


class ApiError(Exception):
    """Raised for input the interface should show as a message, not a crash."""


# ---------------------------------------------------------------------------
# capturing what the modules print
# ---------------------------------------------------------------------------

def traced(fn, *args, **kwargs):
    """Run fn, returning (result, printed_output). The modules print a running
    commentary; the interface shows it rather than discarding it."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        result = fn(*args, **kwargs)
    return result, buf.getvalue()


def _clean(text, limit=8000):
    lines = [ln.rstrip() for ln in text.splitlines()]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    out = "\n".join(lines)
    if len(out) > limit:
        out = out[:limit] + "\n... trace truncated"
    return out


# ---------------------------------------------------------------------------
# module 1 - hospital layout
# ---------------------------------------------------------------------------

# The corridor network and department coordinates from interact_with_module1.py.
DEFAULT_EDGES = [
    ["emergency", "icu", 3],
    ["emergency", "operatingtheatre", 5],
    ["emergency", "outpatient", 12],
    ["emergency", "radiology", 6],
    ["icu", "operatingtheatre", 2],
    ["icu", "laboratories", 6],
    ["radiology", "laboratories", 7],
    ["laboratories", "wards", 3],
    ["wards", "pharmacy", 4],
    ["outpatient", "pharmacy", 8],
    ["outpatient", "radiology", 9],
]

DEFAULT_POSITIONS = {
    "icu": (0, 0),
    "emergency": (2, 2),
    "operatingtheatre": (2, -2),
    "radiology": (5, 1),
    "laboratories": (6, -1),
    "wards": (8, -2),
    "pharmacy": (10, -1),
    "outpatient": (5, -3),
    "administration": (10, 3),
}

# Only used for display. The engine stores the lowercase keys it always has.
DEPARTMENT_LABELS = {
    "icu": "ICU",
    "emergency": "Emergency",
    "operatingtheatre": "Operating theatre",
    "radiology": "Radiology",
    "laboratories": "Laboratories",
    "wards": "Wards",
    "pharmacy": "Pharmacy",
    "outpatient": "Outpatient",
    "administration": "Administration",
}


def label_for(name):
    if name in DEPARTMENT_LABELS:
        return DEPARTMENT_LABELS[name]
    return name.replace("_", " ").capitalize()


# ---------------------------------------------------------------------------
# session
# ---------------------------------------------------------------------------

class Session:
    """Everything the four modules share for one run of the app."""

    def __init__(self):
        self.reset_graph()
        self.reset_registry()
        self.reset_triage()

    # -- module 1 ----------------------------------------------------------
    def reset_graph(self):
        self.graph = Graph()
        self.positions = {}
        trace = io.StringIO()
        with contextlib.redirect_stdout(trace):
            for u, v, w in DEFAULT_EDGES:
                self.graph.add_edge(u.lower(), v.lower(), w)
            self.graph.add_node("administration")  # deliberately isolated
        for name, (x, y) in DEFAULT_POSITIONS.items():
            self.positions[name] = [x, y]
        return _clean(trace.getvalue())

    def graph_state(self):
        nodes = []
        for entry in self.graph.adjacency_list:
            name = entry[0]
            if name not in self.positions:
                self.positions[name] = self._free_position()
            x, y = self.positions[name]
            nodes.append({
                "name": name,
                "label": label_for(name),
                "x": x,
                "y": y,
                "degree": len(entry[1]),
            })
        edges = []
        seen = set()
        for entry in self.graph.adjacency_list:
            u = entry[0]
            for v, w in entry[1]:
                key = tuple(sorted((u, v)))
                if key in seen:
                    continue
                seen.add(key)
                edges.append({"u": u, "v": v, "w": w})
        return {
            "nodes": nodes,
            "edges": edges,
            "adjacency": [
                {
                    "name": e[0],
                    "label": label_for(e[0]),
                    "neighbours": [{"name": v, "label": label_for(v), "w": w} for v, w in e[1]],
                }
                for e in self.graph.adjacency_list
            ],
        }

    def _free_position(self):
        """Place a new department clear of the ones already on the plan."""
        taken = [tuple(p) for p in self.positions.values()]
        for ring in range(1, 12):
            for dx in range(-ring, ring + 1):
                for dy in (-ring, ring):
                    cand = (dx, dy)
                    if cand not in taken:
                        return [cand[0], cand[1]]
            for dy in range(-ring, ring + 1):
                for dx in (-ring, ring):
                    cand = (dx, dy)
                    if cand not in taken:
                        return [cand[0], cand[1]]
        return [0, 0]

    # -- module 2 ----------------------------------------------------------
    def reset_registry(self):
        result, trace = traced(read_csv, PATIENTS_CSV)
        self.table = result
        return _clean(trace)

    def registry_state(self):
        buckets = []
        for i in range(self.table.size):
            chain = self.table.table[i]
            buckets.append({
                "index": i,
                "patients": [patient_dict(p) for p in chain],
            })
        used = sum(1 for b in buckets if b["patients"])
        longest = max([len(b["patients"]) for b in buckets] or [0])
        return {
            "size": self.table.size,
            "count": self.table.count,
            "load": (self.table.count / self.table.size) if self.table.size else 0,
            "buckets_used": used,
            "longest_chain": longest,
            "collisions": sum(max(0, len(b["patients"]) - 1) for b in buckets),
            "buckets": buckets,
        }

    def find_patient(self, pid):
        """Look a patient up without printing - used by the triage module."""
        chain = self.table.table[self.table.hash_func(pid)]
        for p in chain:
            if p.PatientID == pid:
                return p
        return None

    # -- module 3 ----------------------------------------------------------
    def reset_triage(self):
        self.heap = max_heap()
        self.treatment_times = {}

    def triage_state(self):
        rows = []
        for i, req in enumerate(self.heap.heap_array):
            parent = (i - 1) // 2 if i > 0 else None
            p = self.find_patient(req.PatientID)
            rows.append({
                "slot": i,
                "parent": parent,
                "left": 2 * i + 1 if 2 * i + 1 < len(self.heap.heap_array) else None,
                "right": 2 * i + 2 if 2 * i + 2 < len(self.heap.heap_array) else None,
                "PatientID": req.PatientID,
                "Name": p.Name if p else "unknown",
                "Department": p.Department if p else "",
                "UrgencyLevel": req.UrgencyLevel,
                "TreatmentTime": req.TreatmentTime,
                "Priority": round(req.Prioritise, 3),
            })
        return {"heap": rows, "size": len(rows), "depth": heap_depth(len(rows))}


def heap_depth(n):
    d = 0
    while (1 << d) - 1 < n:
        d += 1
    return d


def patient_dict(p):
    return {
        "PatientID": p.PatientID,
        "Name": p.Name,
        "Age": p.Age,
        "Department": p.Department,
        "UrgencyLevel": p.UrgencyLevel,
        "TreatmentStatus": p.TreatmentStatus,
    }


SESSION = Session()

ACTIVE_STATUSES = ["critical", "admitted"]


# ---------------------------------------------------------------------------
# validation helpers
# ---------------------------------------------------------------------------

def need_int(body, key, low=None, high=None, what=None):
    what = what or key
    raw = body.get(key)
    if raw is None or raw == "":
        raise ApiError(f"{what} is required.")
    try:
        value = int(raw)
    except (TypeError, ValueError):
        raise ApiError(f"{what} must be a whole number.")
    if low is not None and value < low:
        raise ApiError(f"{what} must be {low} or more.")
    if high is not None and value > high:
        raise ApiError(f"{what} must be {high} or less.")
    return value


def need_text(body, key, what=None):
    what = what or key
    value = str(body.get(key, "")).strip()
    if not value:
        raise ApiError(f"{what} cannot be empty.")
    return value


# ---------------------------------------------------------------------------
# module 1 endpoints
# ---------------------------------------------------------------------------

def graph_state(body):
    return SESSION.graph_state()


def graph_reset(body):
    trace = SESSION.reset_graph()
    out = SESSION.graph_state()
    out["trace"] = trace
    out["message"] = "Layout restored to the eleven default corridors."
    return out


def graph_add_department(body):
    name = need_text(body, "name", "Department name").lower()
    if name.isdigit():
        raise ApiError("A department name cannot be just a number.")
    if SESSION.graph.find(name) != -1:
        raise ApiError(f"{label_for(name)} is already on the plan.")
    x = need_int(body, "x", -40, 40, "Position across")
    y = need_int(body, "y", -40, 40, "Position down")
    _, trace = traced(SESSION.graph.add_node, name)
    SESSION.positions[name] = [x, y]
    out = SESSION.graph_state()
    out["trace"] = _clean(trace)
    out["message"] = f"{label_for(name)} added with no corridors yet."
    out["focus"] = name
    return out


def graph_add_corridor(body):
    u = need_text(body, "u", "Source department").lower()
    v = need_text(body, "v", "Destination department").lower()
    if u == v:
        raise ApiError("A corridor needs two different departments.")
    w = need_int(body, "w", 1, 1000, "Walking time")
    missing = [label_for(n) for n in (u, v) if SESSION.graph.find(n) == -1]
    if missing:
        raise ApiError(f"Not on the plan: {', '.join(missing)}.")
    _, trace = traced(SESSION.graph.add_edge, u, v, w)
    out = SESSION.graph_state()
    out["trace"] = _clean(trace)
    out["message"] = f"{label_for(u)} to {label_for(v)}, {w} minutes."
    return out


def graph_move_department(body):
    """Dragging a department on the plan only moves the drawing, never the graph."""
    name = need_text(body, "name", "Department").lower()
    if SESSION.graph.find(name) == -1:
        raise ApiError(f"{label_for(name)} is not on the plan.")
    SESSION.positions[name] = [float(body.get("x", 0)), float(body.get("y", 0))]
    return {"ok": True}


def graph_adjacency(body):
    _, trace = traced(SESSION.graph.display)
    return {"trace": _clean(trace)}


def graph_bfs(body):
    start = need_text(body, "start", "Starting department").lower()
    if SESSION.graph.find(start) == -1:
        raise ApiError(f"{label_for(start)} is not on the plan.")
    levels, trace = traced(SESSION.graph.bfs, start)
    reached = sum(len(l) for l in levels)
    total = len(SESSION.graph.adjacency_list)
    return {
        "levels": [[{"name": n, "label": label_for(n)} for n in lv] for lv in levels],
        "trace": _clean(trace),
        "reached": reached,
        "unreachable": total - reached,
        "message": (
            f"{reached} of {total} departments reachable from {label_for(start)}"
            + (f", {total - reached} cut off." if total - reached else ".")
        ),
    }


def graph_dfs(body):
    cycles, trace = traced(SESSION.graph.dfs_cycle)
    return {
        "cycles": [[{"name": n, "label": label_for(n)} for n in c] for c in cycles],
        "trace": _clean(trace),
        "message": (
            "No corridor loops found."
            if not cycles
            else f"{len(cycles)} corridor loop{'s' if len(cycles) > 1 else ''} found."
        ),
    }


def graph_route(body):
    start = need_text(body, "start", "From").lower()
    end = need_text(body, "end", "To").lower()
    for n in (start, end):
        if SESSION.graph.find(n) == -1:
            raise ApiError(f"{label_for(n)} is not on the plan.")
    if start == end:
        return {
            "path": [start], "total": 0, "reachable": True, "trace": "",
            "message": f"Already at {label_for(start)}.",
            "labels": [label_for(start)],
        }
    _, trace = traced(SESSION.graph.dijkstra, start, end)
    route = SESSION.graph.last_route or {}
    reachable = bool(route.get("reachable"))
    return {
        "path": route.get("path", []) if reachable else [],
        "labels": [label_for(n) for n in route.get("path", [])] if reachable else [],
        "total": route.get("total", 0) if reachable else None,
        "reachable": reachable,
        "distances": route.get("distances", []),
        "trace": _clean(trace),
        "message": (
            f"{len(route.get('path', [])) - 1} corridors, {route.get('total')} minutes."
            if reachable
            else f"No corridor route from {label_for(start)} to {label_for(end)}."
        ),
    }


# ---------------------------------------------------------------------------
# module 2 endpoints
# ---------------------------------------------------------------------------

def registry_state(body):
    return SESSION.registry_state()


def registry_reload(body):
    trace = SESSION.reset_registry()
    SESSION.reset_triage()
    out = SESSION.registry_state()
    out["trace"] = trace
    out["message"] = f"{SESSION.table.count} patients loaded from patients.csv."
    return out


def registry_insert(body):
    pid = need_int(body, "PatientID", 1, None, "Patient ID")
    name = need_text(body, "Name", "Name")
    age = need_int(body, "Age", 0, 110, "Age")
    dept = need_text(body, "Department", "Department")
    urgency = need_int(body, "UrgencyLevel", 1, 5, "Urgency level")
    status = need_text(body, "TreatmentStatus", "Treatment status")
    if SESSION.find_patient(pid) is not None:
        raise ApiError(f"Patient ID {pid} is already in the registry.")
    before = SESSION.table.size
    _, trace = traced(SESSION.table.insert, patient(pid, name, age, dept, urgency, status))
    out = SESSION.registry_state()
    out["trace"] = _clean(trace)
    out["focus_bucket"] = SESSION.table.hash_func(pid)
    out["resized"] = SESSION.table.size != before
    out["message"] = (
        f"{name} stored in bucket {SESSION.table.hash_func(pid)}."
        + (f" Load factor passed 0.6, so the table grew to {SESSION.table.size} buckets."
           if SESSION.table.size != before else "")
    )
    return out


def registry_delete(body):
    pid = need_int(body, "PatientID", 1, None, "Patient ID")
    found = SESSION.find_patient(pid)
    if found is None:
        raise ApiError(f"No patient with ID {pid} in the registry.")
    bucket = SESSION.table.hash_func(pid)
    _, trace = traced(SESSION.table.delete, pid)
    removed = [r for r in SESSION.heap.heap_array if r.PatientID == pid]
    SESSION.heap.heap_array = [r for r in SESSION.heap.heap_array if r.PatientID != pid]
    out = SESSION.registry_state()
    out["trace"] = _clean(trace)
    out["focus_bucket"] = bucket
    out["message"] = (
        f"{found.Name} removed from bucket {bucket}."
        + (" Also dropped from the triage queue." if removed else "")
    )
    return out


def registry_search(body):
    pid = need_int(body, "PatientID", 1, None, "Patient ID")
    bucket = SESSION.table.hash_func(pid)
    chain = SESSION.table.table[bucket]
    comparisons = 0
    for p in chain:
        comparisons += 1
        if p.PatientID == pid:
            break
    start = time.perf_counter()
    result, trace = traced(SESSION.table.search, pid)
    elapsed = time.perf_counter() - start
    return {
        "found": result is not None,
        "patient": patient_dict(result) if result else None,
        "bucket": bucket,
        "chain_length": len(chain),
        "comparisons": comparisons,
        "microseconds": round(elapsed * 1_000_000, 1),
        "trace": _clean(trace),
        "message": (
            f"Found in bucket {bucket} after {comparisons} comparison"
            f"{'s' if comparisons != 1 else ''}."
            if result else f"No patient with ID {pid}."
        ),
    }


def registry_update_status(body):
    pid = need_int(body, "PatientID", 1, None, "Patient ID")
    status = need_text(body, "TreatmentStatus", "Treatment status")
    found = SESSION.find_patient(pid)
    if found is None:
        raise ApiError(f"No patient with ID {pid} in the registry.")
    _, trace = traced(found.update_TreatmentStatus, status)
    dropped = False
    if status.lower() not in ACTIVE_STATUSES:
        before = len(SESSION.heap.heap_array)
        SESSION.heap.heap_array = [r for r in SESSION.heap.heap_array if r.PatientID != pid]
        dropped = len(SESSION.heap.heap_array) != before
    out = SESSION.registry_state()
    out["trace"] = _clean(trace)
    out["focus_bucket"] = SESSION.table.hash_func(pid)
    out["message"] = (
        f"{found.Name} is now {status}."
        + (" Left the triage queue, which only holds active patients." if dropped else "")
    )
    return out


def registry_export(body):
    """Writes through module2_read_csv.save_csv, which keeps patients.csv untouched."""
    _, trace = traced(save_csv, SESSION.table, OUTPUT_CSV)
    with open(OUTPUT_CSV, newline="") as f:
        text = f.read()
    return {
        "filename": "module2_output.csv",
        "csv": text,
        "rows": SESSION.table.count,
        "trace": _clean(trace),
        "message": f"{SESSION.table.count} rows written to data/module2_output.csv.",
    }


# ---------------------------------------------------------------------------
# module 3 endpoints
# ---------------------------------------------------------------------------

DEFAULT_TRIAGE_IDS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
DEFAULT_TRIAGE_TIMES = [10, 110, 30, 40, 20, 15, 70, 80, 90, 100]


def triage_state(body):
    return SESSION.triage_state()


def triage_clear(body):
    SESSION.reset_triage()
    out = SESSION.triage_state()
    out["message"] = "Triage queue emptied."
    return out


def triage_build(body):
    """Loads the queue the way interact_with_module3.py does: the first ten patients,
    each with a treatment time, skipping anyone who is not active."""
    SESSION.reset_triage()
    ids = body.get("ids") or DEFAULT_TRIAGE_IDS
    times = body.get("times") or DEFAULT_TRIAGE_TIMES
    admitted, skipped, missing = [], [], []
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        for i, pid in enumerate(ids):
            pid = int(pid)
            minutes = int(times[i]) if i < len(times) else 30
            if minutes <= 0:
                minutes = 1
            p = SESSION.table.search(pid)
            if p is None:
                missing.append(pid)
                continue
            if p.TreatmentStatus.lower() in ACTIVE_STATUSES:
                req = request_patient(p.PatientID, p.UrgencyLevel, minutes)
                SESSION.heap.insert(req)
                SESSION.treatment_times[pid] = minutes
                admitted.append({"PatientID": pid, "Name": p.Name, "minutes": minutes})
            else:
                skipped.append({"PatientID": pid, "Name": p.Name,
                                "status": p.TreatmentStatus})
    out = SESSION.triage_state()
    out["trace"] = _clean(buf.getvalue())
    out["admitted"] = admitted
    out["skipped"] = skipped
    out["missing"] = missing
    bits = [f"{len(admitted)} patients queued"]
    if skipped:
        bits.append(f"{len(skipped)} skipped as inactive")
    if missing:
        bits.append(f"{len(missing)} not in the registry")
    out["message"] = ", ".join(bits) + "."
    return out


def triage_insert(body):
    pid = need_int(body, "PatientID", 1, None, "Patient ID")
    minutes = need_int(body, "TreatmentTime", 1, 100000, "Treatment time")
    p = SESSION.find_patient(pid)
    if p is None:
        raise ApiError(f"No patient with ID {pid} in the registry.")
    if p.TreatmentStatus.lower() not in ACTIVE_STATUSES:
        raise ApiError(
            f"{p.Name} is {p.TreatmentStatus}. The queue only holds critical or admitted patients."
        )
    if any(r.PatientID == pid for r in SESSION.heap.heap_array):
        raise ApiError(f"{p.Name} is already in the queue.")
    req = request_patient(p.PatientID, p.UrgencyLevel, minutes)
    _, trace = traced(SESSION.heap.insert, req)
    SESSION.treatment_times[pid] = minutes
    out = SESSION.triage_state()
    out["trace"] = _clean(trace)
    out["focus"] = pid
    out["message"] = f"{p.Name} queued at priority {req.Prioritise:.3f}."
    return out


def triage_update(body):
    """Mirrors option 2 of interact_with_module3.py: change the urgency in the hash
    table, pull the old request out of the heap, then re-insert at the new priority."""
    pid = need_int(body, "PatientID", 1, None, "Patient ID")
    urgency = need_int(body, "UrgencyLevel", 1, 5, "Urgency level")
    minutes = need_int(body, "TreatmentTime", 1, 100000, "Treatment time")
    p = SESSION.find_patient(pid)
    if p is None:
        raise ApiError(f"No patient with ID {pid} in the registry.")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        p.UrgencyLevel = urgency
        SESSION.table.delete(pid)
        SESSION.table.insert(p)
        SESSION.heap.heap_array = [r for r in SESSION.heap.heap_array if r.PatientID != pid]
        queued = False
        if p.TreatmentStatus.lower() in ACTIVE_STATUSES:
            req = request_patient(p.PatientID, p.UrgencyLevel, minutes)
            SESSION.heap.insert(req)
            SESSION.treatment_times[pid] = minutes
            queued = True
    out = SESSION.triage_state()
    out["trace"] = _clean(buf.getvalue())
    out["focus"] = pid
    out["registry"] = SESSION.registry_state()
    out["message"] = (
        f"{p.Name} now urgency {urgency} at {minutes} minutes."
        if queued
        else f"{p.Name} updated to urgency {urgency}, but stays out of the queue while {p.TreatmentStatus}."
    )
    return out


def triage_extract(body):
    """Takes the top case off the real queue."""
    if SESSION.heap.is_empty():
        raise ApiError("The triage queue is empty.")
    top = SESSION.heap.top()
    p = SESSION.find_patient(top.PatientID)
    _, trace = traced(SESSION.heap.priority_extraction)
    out = SESSION.triage_state()
    out["trace"] = _clean(trace)
    out["extracted"] = {
        "PatientID": top.PatientID,
        "Name": p.Name if p else "unknown",
        "UrgencyLevel": top.UrgencyLevel,
        "TreatmentTime": top.TreatmentTime,
        "Priority": round(top.Prioritise, 3),
    }
    out["message"] = f"{p.Name if p else top.PatientID} sent for treatment."
    return out


def triage_walkthrough(body):
    """Option 3 of interact_with_module3.py: drains a copy of the heap and records the
    array after every extraction, so the interface can step through it."""
    if SESSION.heap.is_empty():
        raise ApiError("The triage queue is empty.")
    temp = max_heap()
    temp.heap_array = SESSION.heap.heap_array.copy()
    steps = []
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        while not temp.is_empty():
            taken = temp.priority_extraction()
            p = SESSION.find_patient(taken.PatientID)
            steps.append({
                "taken": {
                    "PatientID": taken.PatientID,
                    "Name": p.Name if p else "unknown",
                    "UrgencyLevel": taken.UrgencyLevel,
                    "TreatmentTime": taken.TreatmentTime,
                    "Priority": round(taken.Prioritise, 3),
                },
                "remaining": [
                    {"PatientID": r.PatientID, "Priority": round(r.Prioritise, 3)}
                    for r in temp.heap_array
                ],
            })
    return {
        "steps": steps,
        "trace": _clean(buf.getvalue()),
        "message": f"{len(steps)} patients in treatment order. The live queue is untouched.",
    }


# ---------------------------------------------------------------------------
# module 4 endpoints
# ---------------------------------------------------------------------------

ALGORITHMS = {
    "merge": {"label": "Merge sort", "pivot": None, "fn": lambda a: mergesort.mergeSort(a)},
    "quick_left": {"label": "Quicksort", "pivot": "leftmost", "fn": lambda a: qs_left.quickSort(a)},
    "quick_median": {"label": "Quicksort", "pivot": "median of three",
                     "fn": lambda a: qs_median.quickSort_Median3(a)},
    "quick_random": {"label": "Quicksort", "pivot": "random",
                     "fn": lambda a: qs_random.quickSort_Random(a)},
}

ORDER_LABELS = {
    "random data": "Random",
    "nearly sorted data": "Nearly sorted",
    "data in descending order": "Reverse of nearly sorted",
}

MAX_SIZE = 4000


def benchmark_run(body):
    seed = need_int(body, "seed", 0, 10**9, "Seed")
    sizes = body.get("sizes") or [100, 500, 1000]
    try:
        sizes = sorted({int(s) for s in sizes})
    except (TypeError, ValueError):
        raise ApiError("Data sizes must be whole numbers.")
    if not sizes:
        raise ApiError("Pick at least one data size.")
    if max(sizes) > MAX_SIZE:
        raise ApiError(
            f"{max(sizes)} is too large. The data generator sorts with my_sort, a bubble sort, "
            f"so sizes above {MAX_SIZE} take minutes to prepare."
        )
    if min(sizes) < 10:
        raise ApiError("The smallest useful data size is 10.")

    chosen = body.get("algorithms") or list(ALGORITHMS)
    unknown = [a for a in chosen if a not in ALGORITHMS]
    if unknown:
        raise ApiError(f"Unknown algorithm: {', '.join(unknown)}.")

    data, gen_trace = traced(module4_data.list_data, seed, sizes)

    rows = []
    for key in chosen:
        spec = ALGORITHMS[key]
        for size in sizes:
            for order, values in data[size].items():
                array = values.copy()
                try:
                    start = time.perf_counter()
                    spec["fn"](array)
                    elapsed = time.perf_counter() - start
                    ok = all(array[i] <= array[i + 1] for i in range(len(array) - 1))
                    rows.append({
                        "algorithm": key,
                        "label": spec["label"],
                        "pivot": spec["pivot"],
                        "size": size,
                        "order": order,
                        "order_label": ORDER_LABELS.get(order, order),
                        "seconds": elapsed,
                        "sorted": ok,
                        "failed": None,
                    })
                except RecursionError:
                    rows.append({
                        "algorithm": key, "label": spec["label"], "pivot": spec["pivot"],
                        "size": size, "order": order,
                        "order_label": ORDER_LABELS.get(order, order),
                        "seconds": None, "sorted": False,
                        "failed": "recursion limit reached",
                    })

    preview = {}
    for size in sizes:
        preview[size] = {
            order: values[:24] for order, values in data[size].items()
        }

    return {
        "seed": seed,
        "sizes": sizes,
        "rows": rows,
        "preview": preview,
        "orders": [ORDER_LABELS.get(o, o) for o in ORDER_LABELS],
        "trace": _clean(gen_trace, limit=3000),
        "message": f"{len(rows)} runs at seed {seed}.",
    }


def benchmark_options(body):
    return {
        "algorithms": [
            {"key": k, "label": v["label"], "pivot": v["pivot"]}
            for k, v in ALGORITHMS.items()
        ],
        "sizes": [100, 500, 1000, 2000],
        "max_size": MAX_SIZE,
    }


# ---------------------------------------------------------------------------
# routing table
# ---------------------------------------------------------------------------

ROUTES = {
    "graph/state": graph_state,
    "graph/reset": graph_reset,
    "graph/add_department": graph_add_department,
    "graph/add_corridor": graph_add_corridor,
    "graph/move_department": graph_move_department,
    "graph/adjacency": graph_adjacency,
    "graph/bfs": graph_bfs,
    "graph/dfs": graph_dfs,
    "graph/route": graph_route,

    "registry/state": registry_state,
    "registry/reload": registry_reload,
    "registry/insert": registry_insert,
    "registry/delete": registry_delete,
    "registry/search": registry_search,
    "registry/update_status": registry_update_status,
    "registry/export": registry_export,

    "triage/state": triage_state,
    "triage/build": triage_build,
    "triage/clear": triage_clear,
    "triage/insert": triage_insert,
    "triage/update": triage_update,
    "triage/extract": triage_extract,
    "triage/walkthrough": triage_walkthrough,

    "benchmark/options": benchmark_options,
    "benchmark/run": benchmark_run,
}


def dispatch(path, body):
    handler = ROUTES.get(path)
    if handler is None:
        raise ApiError(f"No such action: {path}")
    return handler(body or {})
