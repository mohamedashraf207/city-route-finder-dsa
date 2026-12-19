# City Route Finder

A desktop application that finds routes between cities. It is **Project 6** of my Data Structures course.

Cities and roads are stored in a **graph** built entirely from **data structures I wrote myself** (linked list, stack, queue). Routes are found with **BFS** and **DFS**. The app has a dark GUI with a zoomable, pannable map.

![language](https://img.shields.io/badge/python-3.10%2B-blue) ![gui](https://img.shields.io/badge/GUI-CustomTkinter-a78bfa)

---

## Features

- Add cities and two-way roads (the weight is the real distance in km).
- Find a route between two cities with **BFS** (fewest stops) or **DFS** (first path found).
- Shows the route highlighted on the map and the total distance in km.
- Comes with a pre-loaded sample map of 9 Egyptian cities and 14 roads, or start from an empty map.
- Drag cities to rearrange the map, scroll to zoom (50% to 400%), drag empty space to pan.
- Save the map to a JSON file and load it again.
- Friendly error messages (unknown city, duplicate road, invalid distance, and so on).

---

## Getting started

**Requirements:** Python 3.10 or newer, and the `customtkinter` package.

```bash
pip install -r requirements.txt
python main.py
```

Always start the app from the project root with `main.py`. Running a file inside `gui/` directly will fail with an import error.

### Running the tests

```bash
python test_cli.py     # 80 checks on the data structures logic (no window needed)
python test_gui.py     # 69 checks on the GUI (opens a window briefly)
```

---

## Project structure

```
city-route-finder/
├── main.py                 # entry point: loads the sample map and starts the GUI
├── data_structures.py      # Node, LinkedList, LinkedStack, LinkedQueue (written by hand)
├── graph.py                # City and CityGraph: the whole logic of the project
├── storage.py              # save_map / load_map (JSON)
├── data/
│   └── sample_map.json     # the pre-loaded Egypt map
├── gui/
│   ├── theme.py            # colors, sizes, fonts
│   ├── app.py              # main window and button actions
│   ├── sidebar.py          # forms: add city, add road, find route
│   ├── map_canvas.py       # the map: drawing, dragging, zoom and pan
│   └── results_bar.py      # the strip that shows the found route
├── test_cli.py
├── test_gui.py
└── requirements.txt
```

How the files depend on each other:

```
data_structures.py  ->  graph.py  ->  storage.py / gui/
   (the tools)          (the logic)     (save/load and the window)
```

The GUI and `storage.py` only call `graph.py`. All the algorithms live in `graph.py`.

---

## How it works

### The graph

The map is a **graph**: cities are vertices, roads are edges, and each edge has a weight (km). Roads are two-way.

It is stored as an **adjacency list**:

| Structure | Where it is used | Why |
|---|---|---|
| **Array** (Python list) `CityGraph.cities` | all cities | the index is the city's ID, access is O(1) |
| **Singly linked list** `City.neighbors` | the roads of each city | adding a road is O(1) thanks to the `tail` pointer |
| **Stack** (`LinkedStack`) | DFS | last in, first out: go deep first |
| **Queue** (`LinkedQueue`) | BFS | first in, first out: go level by level |
| **Arrays** `visited` and `parent` | inside BFS and DFS | indexed by city number |

Example: Alexandria (0), Tanta (1), Cairo (2), with roads Alexandria-Tanta 130 km and Alexandria-Cairo 220 km:

```
cities = [ Alexandria , Tanta , Cairo ]
              0           1       2

Alexandria.neighbors:  [1 | 130] -> [2 | 220] -> None
Tanta.neighbors:       [0 | 130] -> None
Cairo.neighbors:       [0 | 220] -> None
```

Each node is `[data = neighbor index | weight = km]`. Every road is stored **twice** (once in each city's list), because roads are two-way.

### `data_structures.py`

| Class | Main operations |
|---|---|
| `Node` | `data`, `weight`, `next` |
| `LinkedList` | `insert_front`, `insert_back` (O(1) with `tail`), `find` (returns the node), `delete`, `display_linkedList` |
| `LinkedStack` | `push`, `pop`, `peek`, `is_empty`, `size` (all O(1)) |
| `LinkedQueue` | `enqueue`, `dequeue`, `peek`, `is_empty` (all O(1)) |

### `graph.py`

| Function | What it does |
|---|---|
| `get_city(name)` | linear search, returns the index or `-1` |
| `add_city(name, x, y)` | trims the name, rejects empty or duplicate names, returns the new index |
| `add_route(a, b, km)` | validates everything first, then inserts the road in both lists |
| `remove_route(a, b)` | removes the road from both lists |
| `show_graph()` | prints the adjacency list |
| `bfs(start, goal)` | breadth-first search with a queue |
| `dfs(start, goal)` | depth-first search with a stack |
| `_build_path(parent, goal)` | rebuilds the route by following `parent` backwards, then reverses it |
| `path_distance(path)` | adds up the km along a route |

Both searches return a list of city indices, `[start]` if start equals goal, `[]` if there is no route, and raise `ValueError` for an unknown city.

**BFS** marks a city as visited when it is enqueued. It explores level by level, so it finds the route with the **fewest roads**. It does not minimize km.

**DFS** marks a city as visited when it is **popped** (not when it is pushed). A city can be pushed more than once, so `if visited[current]: continue` skips repeats. This keeps the real depth-first behavior. DFS finds **a** route, not necessarily a short one.

Neither algorithm minimizes distance. For example, from Alexandria to Shebin El-Kom both find a 2-road route, but BFS may return 285 km (via Cairo) while DFS returns 165 km (via Tanta). Shortest distance needs Dijkstra (see Future work).

### Complexity

V = number of cities, E = number of roads, L = cities in a route.

| Operation | Time |
|---|---|
| `get_city`, `add_city` | O(V) |
| `add_route`, `remove_route` | about O(V) |
| `show_graph`, `bfs`, `dfs` | O(V + E) |
| `_build_path` | O(L) |
| `path_distance` | O(L x roads per city) |

### Design decisions

- **Indices never change.** There is no "delete city" feature, because deleting one would shift the indices stored in every neighbor node.
- **Validate before inserting.** `add_route` checks all the rules before touching either list, so a failed call can never leave a one-way road.
- **Own data structures.** Python's `list` is used only as the plain array. `deque`, `set` and `dict` are not used for the graph logic.

---

## Using the app

1. **Add city:** type a name and press *Add*. New cities appear in a free spot on the map; drag them where you want.
2. **Add road:** choose *From* and *To*, type the distance in km, press *Add road*.
3. **Find route:** choose the two cities, pick **BFS** or **DFS**, press *Find route*. The route is highlighted and the total km is shown at the bottom.
4. **Zoom and pan:** mouse wheel zooms around the pointer. Drag empty space to pan. The **+**, **-** and **Fit** buttons are in the top-right of the map.
5. **Save / Load / New map:** buttons in the top bar.

---

## Map file format

Maps are saved as JSON. Each road is written once.

```json
{
  "cities": [
    {"name": "Alexandria", "x": 110, "y": 90},
    {"name": "Tanta",      "x": 330, "y": 150}
  ],
  "routes": [
    {"from": "Alexandria", "to": "Tanta", "km": 130}
  ]
}
```

`x` and `y` are only used to draw the city. Loading rebuilds the graph through `add_city` and `add_route`, so all the normal validation applies.

---

## Known limitations

- BFS and DFS do not find the route with the fewest kilometers.
- Cities cannot be deleted (see design decisions).
- `get_city` is a linear search, so name lookups are O(V). This is fine for maps of this size.
- Loading a map file whose values have the wrong type (for example `"km"` as text) is not fully validated yet.

## Future work

- **Dijkstra** for the shortest route in km (needs a priority queue).
- A button to remove a road from the GUI.
- Delete city (would need re-indexing).
- Show BFS and DFS results side by side.
- Stricter validation when loading map files.

---

## Author

Mohamed, Computer Science and Artificial Intelligence, Menoufia National University.
Data Structures course, Project 6: City Route Finder.