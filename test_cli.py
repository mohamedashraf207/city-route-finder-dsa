import os
import tempfile
from graph import CityGraph
from storage import save_map, load_map

passed = 0
failed = 0


def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
        print("PASS  " + name)
    else:
        failed += 1
        print("FAIL  " + name)


def raises_value_error(function, text=None):
    # True if the function raises ValueError (and the message contains `text`, if given)
    try:
        function()
    except ValueError as error:
        return text is None or text in str(error)
    return False


def neighbors_of(graph, name):
    # Returns [(neighbor_name, km), ...] in list order, read straight from the linked list
    result = []
    curr = graph.cities[graph.get_city(name)].neighbors.head
    while curr:
        result.append((graph.cities[curr.data].name, curr.weight))
        curr = curr.next
    return result


def build_map():
    g = CityGraph()
    for name in ("Cairo", "Alexandria", "Giza", "Tanta", "Mansoura"):
        g.add_city(name)
    g.add_route("Cairo", "Alexandria", 220)
    g.add_route("Cairo", "Giza", 25)
    g.add_route("Cairo", "Tanta", 90)
    g.add_route("Tanta", "Mansoura", 60)
    return g


# ---------------------------------------------------------------- add_city
print("\n== add_city / get_city ==")
g = CityGraph()
check("add_city returns indices 0, 1, 2",
      [g.add_city("Cairo"), g.add_city("Alexandria"), g.add_city("Giza")] == [0, 1, 2])
check("add_city strips spaces", g.add_city("  Tanta ") == 3 and g.cities[3].name == "Tanta")
check("duplicate city is rejected", raises_value_error(lambda: g.add_city("Cairo"), "Cairo"))
check("empty name is rejected", raises_value_error(lambda: g.add_city("   ")))
check("get_city finds an existing city", g.get_city("Giza") == 2)
check("get_city returns -1 for a missing city", g.get_city("Nowhere") == -1)
check("every city has its own neighbors list",
      g.cities[0].neighbors is not g.cities[1].neighbors)

# ---------------------------------------------------------------- add_route
print("\n== add_route ==")
g = build_map()
check("road is stored in both directions with the same km",
      ("Alexandria", 220) in neighbors_of(g, "Cairo") and ("Cairo", 220) in neighbors_of(g, "Alexandria"))
check("city with no roads has an empty list", neighbors_of(g, "Giza") == [("Cairo", 25)] and
      CityGraph().cities == [])
check("duplicate road is rejected (both directions)",
      raises_value_error(lambda: g.add_route("Cairo", "Alexandria", 5), "Duplicate")
      and raises_value_error(lambda: g.add_route("Alexandria", "Cairo", 5), "Duplicate"))
check("a rejected duplicate does not change the km", ("Alexandria", 220) in neighbors_of(g, "Cairo"))
check("unknown city is rejected",
      raises_value_error(lambda: g.add_route("Cairo", "Paris", 5), "Unknown")
      and raises_value_error(lambda: g.add_route("Paris", "Cairo", 5), "Unknown"))
check("road from a city to itself is rejected", raises_value_error(lambda: g.add_route("Cairo", "Cairo", 5)))
check("km of 0 is rejected", raises_value_error(lambda: g.add_route("Giza", "Mansoura", 0)))
check("negative km is rejected", raises_value_error(lambda: g.add_route("Giza", "Mansoura", -4)))
check("rejected roads left no half-added entries",
      neighbors_of(g, "Giza") == [("Cairo", 25)] and neighbors_of(g, "Mansoura") == [("Tanta", 60)])

# ---------------------------------------------------------------- remove_route
print("\n== remove_route ==")
g = build_map()
g.remove_route("Cairo", "Giza")          # Giza is the middle neighbor of Cairo
check("middle road removed from both lists",
      neighbors_of(g, "Cairo") == [("Alexandria", 220), ("Tanta", 90)] and neighbors_of(g, "Giza") == [])

g = build_map()
g.remove_route("Cairo", "Alexandria")    # first neighbor (head) of Cairo
check("first road (head) removed from both lists",
      neighbors_of(g, "Cairo") == [("Giza", 25), ("Tanta", 90)] and neighbors_of(g, "Alexandria") == [])

g = build_map()
g.remove_route("Cairo", "Tanta")         # last neighbor (tail) of Cairo
check("last road (tail) removed from both lists",
      neighbors_of(g, "Cairo") == [("Alexandria", 220), ("Giza", 25)]
      and neighbors_of(g, "Tanta") == [("Mansoura", 60)])
g.add_route("Cairo", "Mansoura", 120)
check("can add a road after removing the tail one",
      neighbors_of(g, "Cairo") == [("Alexandria", 220), ("Giza", 25), ("Mansoura", 120)])

g = build_map()
g.remove_route("Mansoura", "Tanta")      # order of the two names does not matter
check("order of names does not matter", neighbors_of(g, "Mansoura") == []
      and neighbors_of(g, "Tanta") == [("Cairo", 90)])

g = build_map()
g.remove_route("Cairo", "Giza")
g.add_route("Cairo", "Giza", 30)
check("a removed road can be added again with a new km",
      ("Giza", 30) in neighbors_of(g, "Cairo") and neighbors_of(g, "Giza") == [("Cairo", 30)])

g = build_map()
check("removing a road that does not exist is rejected",
      raises_value_error(lambda: g.remove_route("Giza", "Mansoura"), "does not exist"))
check("removing an unknown city is rejected",
      raises_value_error(lambda: g.remove_route("Cairo", "Paris"), "Unknown")
      and raises_value_error(lambda: g.remove_route("Paris", "Cairo"), "Unknown"))
check("rejected removals changed nothing",
      neighbors_of(g, "Cairo") == [("Alexandria", 220), ("Giza", 25), ("Tanta", 90)])
g.remove_route("Cairo", "Giza")
check("removing the same road twice is rejected the second time",
      raises_value_error(lambda: g.remove_route("Cairo", "Giza"), "does not exist"))

g = build_map()
for other in ("Alexandria", "Giza", "Tanta"):
    g.remove_route("Cairo", other)
check("removing every road of a city leaves its list empty", neighbors_of(g, "Cairo") == [])
check("the other roads are untouched", neighbors_of(g, "Tanta") == [("Mansoura", 60)])

# ---------------------------------------------------------------- bfs / dfs / path_distance
print("\n== bfs / dfs / path_distance ==")


def names(graph, path):
    return [graph.cities[i].name for i in path]


def is_valid_path(graph, path, start, goal):
    # starts at start, ends at goal, every step is a real road, no city repeated
    if len(path) == 0 or path[0] != graph.get_city(start) or path[-1] != graph.get_city(goal):
        return False
    if len(set(path)) != len(path):
        return False
    for i in range(len(path) - 1):
        if graph.cities[path[i]].neighbors.find(path[i + 1]) is None:
            return False
    return True


g = build_map()   # Cairo(0) Alexandria(1) Giza(2) Tanta(3) Mansoura(4)
check("bfs Cairo -> Mansoura = Cairo, Tanta, Mansoura",
      names(g, g.bfs("Cairo", "Mansoura")) == ["Cairo", "Tanta", "Mansoura"])
check("dfs Cairo -> Mansoura = Cairo, Tanta, Mansoura",
      names(g, g.dfs("Cairo", "Mansoura")) == ["Cairo", "Tanta", "Mansoura"])
check("bfs works in the other direction", names(g, g.bfs("Mansoura", "Alexandria")) ==
      ["Mansoura", "Tanta", "Cairo", "Alexandria"])
check("dfs works in the other direction", is_valid_path(g, g.dfs("Mansoura", "Alexandria"), "Mansoura", "Alexandria"))
check("bfs start == goal returns just that city", g.bfs("Giza", "Giza") == [2])
check("dfs start == goal returns just that city", g.dfs("Giza", "Giza") == [2])
check("bfs neighbor of start", names(g, g.bfs("Cairo", "Giza")) == ["Cairo", "Giza"])
check("dfs neighbor of start", names(g, g.dfs("Cairo", "Giza")) == ["Cairo", "Giza"])

g.add_city("Aswan")   # isolated city
check("bfs no path returns []", g.bfs("Cairo", "Aswan") == [])
check("dfs no path returns []", g.dfs("Cairo", "Aswan") == [])
check("bfs from the isolated city returns []", g.bfs("Aswan", "Cairo") == [])
check("bfs unknown start/goal is rejected",
      raises_value_error(lambda: g.bfs("Paris", "Cairo"), "Unknown") and raises_value_error(lambda: g.bfs("Cairo", "Paris"), "Unknown"))
check("dfs unknown start/goal is rejected",
      raises_value_error(lambda: g.dfs("Paris", "Cairo"), "Unknown") and raises_value_error(lambda: g.dfs("Cairo", "Paris"), "Unknown"))

# a map with cycles (must not loop forever)
g = build_map()
g.add_route("Giza", "Tanta", 70)          # triangle Cairo-Giza-Tanta
g.add_route("Alexandria", "Giza", 190)    # another cycle
check("bfs on a map with cycles still terminates and is valid",
      is_valid_path(g, g.bfs("Alexandria", "Mansoura"), "Alexandria", "Mansoura"))
check("dfs on a map with cycles still terminates and is valid",
      is_valid_path(g, g.dfs("Alexandria", "Mansoura"), "Alexandria", "Mansoura"))
check("bfs finds the fewest stops (Alexandria -> Mansoura = 4 cities)",
      len(g.bfs("Alexandria", "Mansoura")) == 4)

# BFS and DFS can disagree: Start has a direct road to Goal, and also a long detour
g = CityGraph()
for name in ("Start", "Goal", "A", "B", "C"):
    g.add_city(name)
g.add_route("Start", "Goal", 100)    # direct road
g.add_route("Start", "A", 10)        # detour Start-A-B-C-Goal
g.add_route("A", "B", 10)
g.add_route("B", "C", 10)
g.add_route("C", "Goal", 10)
bfs_path = g.bfs("Start", "Goal")
dfs_path = g.dfs("Start", "Goal")
check("bfs takes the direct road (fewest stops)", names(g, bfs_path) == ["Start", "Goal"])
check("dfs takes the long detour", names(g, dfs_path) == ["Start", "A", "B", "C", "Goal"])
check("dfs result is still a valid path", is_valid_path(g, dfs_path, "Start", "Goal"))
check("path_distance: direct road = 100 km", g.path_distance(bfs_path) == 100)
check("path_distance: detour = 40 km (shorter in km even though more stops)", g.path_distance(dfs_path) == 40)

g = build_map()
check("path_distance Cairo, Tanta, Mansoura = 150 km", g.path_distance(g.bfs("Cairo", "Mansoura")) == 150)
check("path_distance of a single city = 0", g.path_distance([0]) == 0)
check("path_distance of an empty path = 0", g.path_distance([]) == 0)
check("path_distance rejects a path with a missing road", raises_value_error(lambda: g.path_distance([1, 4]), "valid"))

# nothing changed by searching: visited/parent are local, the map is untouched
before = [neighbors_of(g, n) for n in ("Cairo", "Alexandria", "Giza", "Tanta", "Mansoura")]
g.bfs("Cairo", "Mansoura"); g.dfs("Cairo", "Mansoura")
after = [neighbors_of(g, n) for n in ("Cairo", "Alexandria", "Giza", "Tanta", "Mansoura")]
check("searching does not change the map", before == after)
g.bfs("Cairo", "Mansoura")
check("running the same search twice gives the same answer",
      g.bfs("Cairo", "Mansoura") == g.bfs("Cairo", "Mansoura") and g.dfs("Cairo", "Mansoura") == g.dfs("Cairo", "Mansoura"))

# ---------------------------------------------------------------- save / load
print("\n== save_map / load_map ==")


def all_roads(graph):
    # Every road as (name, other_name, km), read from every list. Order does not matter.
    roads = set()
    for city in graph.cities:
        for other_name, km in neighbors_of(graph, city.name):
            roads.add((city.name, other_name, km))
    return roads


def all_cities(graph):
    return [(c.name, c.x, c.y) for c in graph.cities]


temp_folder = tempfile.mkdtemp()
temp_file = os.path.join(temp_folder, "test_map.json")

g = build_map()
g.cities[0].x, g.cities[0].y = 300, 200
g.cities[1].x, g.cities[1].y = 150, 80
save_map(g, temp_file)
loaded = load_map(temp_file)
check("round trip keeps the cities (names, positions, order)", all_cities(loaded) == all_cities(g))
check("round trip keeps every road in both directions with its km", all_roads(loaded) == all_roads(g))
check("loaded map is fully usable: bfs works",
      names(loaded, loaded.bfs("Cairo", "Mansoura")) == ["Cairo", "Tanta", "Mansoura"])
check("loaded map is fully usable: path_distance works",
      loaded.path_distance(loaded.bfs("Cairo", "Mansoura")) == 150)
loaded.add_city("Aswan")
loaded.add_route("Aswan", "Cairo", 880)
check("loaded map accepts new cities and roads",
      loaded.get_city("Aswan") == 5 and ("Aswan", 880) in neighbors_of(loaded, "Cairo")
      and ("Cairo", 880) in neighbors_of(loaded, "Aswan"))
check("loading did not touch the saved file's map (original unchanged)", len(g.cities) == 5)

with open(temp_file) as f:
    text = f.read()
check("the file stores each road only once", text.count('"km"') == 4)

empty_file = os.path.join(temp_folder, "empty.json")
save_map(CityGraph(), empty_file)
empty = load_map(empty_file)
check("empty map saves and loads", len(empty.cities) == 0)

lone_file = os.path.join(temp_folder, "lone.json")
lone = CityGraph()
lone.add_city("Cairo", 10, 20)
save_map(lone, lone_file)
check("map with a city but no roads saves and loads", all_cities(load_map(lone_file)) == [("Cairo", 10, 20)])

save_map(build_map(), temp_file)
save_map(lone, temp_file)
check("saving again overwrites the old file", all_cities(load_map(temp_file)) == [("Cairo", 10, 20)])

try:
    load_map(os.path.join(temp_folder, "does_not_exist.json"))
    missing_ok = False
except FileNotFoundError:
    missing_ok = True
check("loading a missing file raises FileNotFoundError", missing_ok)

bad_json = os.path.join(temp_folder, "bad.json")
with open(bad_json, "w") as f:
    f.write("this is not json {")
check("a file that is not JSON raises ValueError", raises_value_error(lambda: load_map(bad_json)))

wrong_shape = os.path.join(temp_folder, "wrong.json")
with open(wrong_shape, "w") as f:
    f.write('{"cities": []}')
check("a file without 'routes' raises ValueError", raises_value_error(lambda: load_map(wrong_shape), "routes"))

unknown_city = os.path.join(temp_folder, "unknown.json")
with open(unknown_city, "w") as f:
    f.write('{"cities": [{"name": "Cairo"}], "routes": [{"from": "Cairo", "to": "Paris", "km": 5}]}')
check("a road to a city not in the file raises ValueError", raises_value_error(lambda: load_map(unknown_city), "Unknown"))

no_position = os.path.join(temp_folder, "nopos.json")
with open(no_position, "w") as f:
    f.write('{"cities": [{"name": "Cairo"}], "routes": []}')
check("a city without x/y loads with position 0, 0", all_cities(load_map(no_position)) == [("Cairo", 0, 0)])

# ---------------------------------------------------------------- the sample map
print("\n== data/sample_map.json ==")
sample_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "sample_map.json")
sample = load_map(sample_path)
sample_roads = all_roads(sample)
check("sample map loads and has 9 cities", len(sample.cities) == 9)
check("sample map has 14 roads (28 entries, one per direction)", len(sample_roads) == 28)
check("every sample road works both ways with the same km",
      all((b, a, km) in sample_roads for (a, b, km) in sample_roads))
check("every sample road has a positive km", all(km > 0 for (_, _, km) in sample_roads))
positions = [(c.x, c.y) for c in sample.cities]
check("every sample city has its own position (no two on top of each other)", len(set(positions)) == 9)
check("all sample positions fit a 800 x 500 canvas",
      all(0 <= c.x <= 800 and 0 <= c.y <= 500 for c in sample.cities))
everyone_reachable = True
for city in sample.cities:
    if sample.bfs("Cairo", city.name) == []:
        everyone_reachable = False
check("every sample city can be reached from Cairo", everyone_reachable)
check("sample: bfs Alexandria -> Suez is valid",
      is_valid_path(sample, sample.bfs("Alexandria", "Suez"), "Alexandria", "Suez"))
check("sample: bfs Alexandria -> Suez = Alexandria, Cairo, Suez (350 km)",
      names(sample, sample.bfs("Alexandria", "Suez")) == ["Alexandria", "Cairo", "Suez"]
      and sample.path_distance(sample.bfs("Alexandria", "Suez")) == 350)
check("sample: dfs finds a valid path too",
      is_valid_path(sample, sample.dfs("Alexandria", "Suez"), "Alexandria", "Suez"))
print("-- the sample map as show_graph prints it:")
sample.show_graph()

# ---------------------------------------------------------------- show_graph
print("\n== show_graph (look at this output yourself) ==")
g = build_map()
g.show_graph()
print("-- after removing Cairo-Giza and adding Giza-Mansoura (40 km):")
g.remove_route("Cairo", "Giza")
g.add_route("Giza", "Mansoura", 40)
g.show_graph()
print("-- empty map:")
CityGraph().show_graph()

# ---------------------------------------------------------------- summary
print("\n" + "=" * 40)
print(f"{passed} passed, {failed} failed")