# Critical Care console

A browser-based interface for a Critical Care Optimisation application, designed to support hospital efficiency. The application implements key data structures and algorithms, including hash tables, max-heaps, graph structures and sorting algorithms, to support its core functionality. These components are integrated into the application and executed when users interact with the browser interface, providing a more accessible and interactive experience.

## Running it

```
python3 app.py
```

That is all. Only the Python standard library is used, there is nothing to
install, and matplotlib is no longer needed. A browser opens at
`http://127.0.0.1:8000/`; the server listens on localhost only and is not
reachable from other machines.

```
python3 app.py --port 9000      choose the port
python3 app.py --no-browser     start without opening a browser
python3 app.py --verbose        log every request
```

If port 8000 is busy the next free port up to 8019 is used, and the one chosen
is printed in the terminal. Stop the server with Ctrl+C.

Python 3.9 or newer. Tested on 3.13.

## The four tabs

**1 · Hospital plan** — departments and corridors drawn as a floor plan on the
same x/y coordinates `interact_with_module1.py` used. Pick two departments and
Dijkstra's route is drawn over the corridors with each stop numbered and each
leg's walking time listed. *Show levels* runs BFS and shades departments by how
many corridors away they are; *Find corridor loops* runs the DFS cycle search.
Departments can be dragged to tidy the plan — that moves the drawing only, never
the graph. A department with no corridors yet is drawn with a dashed outline.

**2 · Patient registry** — the hash table drawn bucket by bucket, so a collision
is something visible rather than something described. The load factor meter
marks 0.6, the point at which `module2_HashTable` doubles the table; admit
enough patients and the resize happens in front of you. A lookup reports which
bucket was hit, how many records in that bucket's chain were compared, and how
long it took. *Download CSV* writes through `save_csv`, so `patients.csv` itself
is never overwritten.

**3 · Triage queue** — the heap drawn twice over: as the binary tree it
represents, and as the array it really is, with slot numbers shown on both so
the 2i+1 / 2i+2 relationship is visible. Clicking a patient loads them into the
reassessment form. *Show treatment order* drains a copy of the heap and lets you
step through the extraction one patient at a time, leaving the live queue alone.
The queue reads from module 2's table, so discharging a patient in the registry
removes them here too.

**4 · Sort benchmark** — one chart per data size, each comparing the chosen
algorithms across the three data orders `module4_data.list_data` generates. The
seed is yours to set, so a run can be repeated exactly. Every number is also in
the table underneath, with the fastest run for each size and data order in bold.

The strip along the bottom of every tab shows what the module printed while it
ran — the insertion messages, the resize notice, the heap arrays, the adjacency
list. Those `print` calls are kept rather than discarded.

## Layout

```
app.py              the server: static files and a JSON endpoint per action
api.py              adapter - holds the session state and turns module calls
                    into data the browser can draw
engine/             the assignment modules (see changes below)
static/             index.html, app.css, and one file per tab
data/patients.csv   the 20 patients
data/module2_output.csv   written by Download CSV
original_cli/       the original interact_with_* menus and the test files,
                    kept as they were and still runnable
```

`original_cli/` imports from the folder it sits in, so to run the old menus,
copy the engine files alongside them first:

```
cp engine/*.py data/patients.csv original_cli/
cd original_cli && python3 interact_with_module1.py
```

## Changes made to the module files

Everything below is marked with a `#FIX:` or `#ADDED:` comment at the line it
affects, so it can be found or reverted easily. Nothing else in the algorithms
was touched.

**1. `module1.py` — `dfs_cycle` never backtracked.** The line

```python
last_item, path = my_pop(path)
```

rebinds the local name `path` to the new list `my_pop` returns. The caller's
list is untouched, so nodes were never removed on the way back up and the path
kept growing. Stale entries then matched the `neigh in path` test and produced
cycles that do not exist. On a triangle a–b–c with a tail edge c–d, the old code
reported two cycles, the second being `['c', 'd', 'c']` — walking an edge and
back is not a cycle. The fix writes the trimmed list back in place:

```python
last_item, trimmed = my_pop(path)
path[:] = trimmed
```

`my_pop` is still the function doing the work.

This one matters beyond the app, because it changes the output of
`test_module1.py` on the assignment's own eleven-corridor graph. Before the fix
it reported **eight** cycles; six of them walk corridors that are not in the
graph:

| reported before the fix | verdict |
|---|---|
| Emergency → ICU → OperatingTheatre → Emergency | real |
| Emergency → ICU → OperatingTheatre → Laboratories → Radiology → Emergency | no OperatingTheatre–Laboratories corridor |
| Emergency → ICU → OperatingTheatre → Laboratories → Radiology → Outpatient → Emergency | no OperatingTheatre–Laboratories corridor |
| Laboratories → Radiology → Outpatient → Pharmacy → Wards → Laboratories | real |
| Wards → Wards | not a cycle at all |
| OperatingTheatre → Laboratories → Radiology → Outpatient → Pharmacy → Wards → OperatingTheatre | two corridors missing |
| Outpatient → Pharmacy → Wards → Outpatient | no Wards–Outpatient corridor |
| Radiology → Outpatient → Pharmacy → Wards → Radiology | no Wards–Radiology corridor |

After the fix it reports four, and every one of them is a walk that actually
exists in the graph:

```
Emergency -> ICU -> OperatingTheatre -> Emergency
Emergency -> ICU -> Laboratories -> Radiology -> Emergency
Emergency -> ICU -> Laboratories -> Radiology -> Outpatient -> Emergency
Laboratories -> Radiology -> Outpatient -> Pharmacy -> Wards -> Laboratories
```

If the old cycle list was quoted anywhere in the report, it will need redoing.

**2. `module1.py` — unused matplotlib import removed.** The `Graph` class never
referenced `plt`; the plotting all lived in `interact_with_module1.py`. Dropping
the import is what makes the app dependency-free. `original_cli/` still imports
pyplot and still works.

**3. `module4_data.py` — reversed copy and dictionary entry built inside the
swap loop.** Both blocks were indented one level too deep, so they were rebuilt
once per swap — `x * 0.1` times — instead of once per data size. The final
values were correct, so the results were never wrong, but at size 1000 it meant
roughly 100,000 wasted list operations. The inner counter was also named `i`,
shadowing the swap index from the enclosing loop; it is now `k`.

**4. `module4_data.py` — `list_data(seed, sizes=None)`.** A second parameter was
added so the interface can offer other data sizes. Called with one argument it
behaves exactly as before and still uses `[100, 500, 1000]`.

**5. `module1.py` — return values added to `bfs`, `dfs_cycle` and `dijkstra`.**
`bfs` and `dfs_cycle` returned nothing and printed their results, so the
interface had no way to draw them; they now return the levels and the cycles
respectively. All printing is unchanged. `dijkstra` still returns the path and
nothing else — `interact_with_module1.py` assigns that return value, so changing
it would have broken the original menu. The total walking time and the
per-department distances, which were previously only printed, are stored on the
instance as `self.last_route` instead.

## Two things worth knowing

**Merge sort is slower than it should be, and it is not the algorithm's fault.**
In `module4_merge_sort.merge`, the loop condition is

```python
while x < my_length(left) and y < my_length(right):
```

`my_length` counts by iterating, so it is O(n). Calling it inside the condition
means it runs on every pass of the loop, which adds a whole factor of n to the
merge. That is why merge sort benchmarks 30–50× slower than the quicksorts here
rather than being broadly comparable. Reading the two lengths into variables
before the loop — still using `my_length`, just twice instead of 2n times —
gives identical output and these timings:

| items | as written | lengths read once | difference |
|-------|-----------|-------------------|------------|
| 500   | 0.0076 s  | 0.0006 s          | 11.7× |
| 1000  | 0.0294 s  | 0.0015 s          | 20.2× |
| 2000  | 0.1261 s  | 0.0029 s          | 43.4× |

The gap widening with n is the giveaway that it is an extra O(n) factor rather
than a constant overhead. This has deliberately **not** been changed, because
the timing table is part of what the assignment is being marked on and altering
it would change the results. It is worth a sentence in the report either way.

**The third data order is "reverse of nearly sorted", not descending.** In
`list_data` the reversed copy is built from `nearly_sorted` *after* the 10%
swaps, so it comes out nearly descending rather than strictly descending. That
is a perfectly good third test case, and the interface labels it as what it
actually is. The dictionary key in the module is still
`"data in descending order"`.
