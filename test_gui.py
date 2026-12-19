"""Clicks through the whole GUI without a human. Run with:  python test_gui.py
(it opens the window for a moment; message boxes are replaced so nothing blocks)"""
import os, sys, tempfile, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); os.chdir(HERE)
from tkinter import messagebox
from storage import load_map
from gui.app import App
from gui import sidebar as sb

errors = []
messagebox.showerror = lambda title, msg, **kw: errors.append(msg)
messagebox.askyesno = lambda *a, **kw: True

passed = failed = 0
def check(name, cond):
    global passed, failed
    if cond: passed += 1; print("PASS ", name)
    else: failed += 1; print("FAIL ", name)


app = App(load_map("data/sample_map.json"), "Egypt sample map")
app.geometry("1180x680+0+0"); app.update(); app.update()

# ---- startup
check("starts with 9 cities / 14 roads in the subtitle", "9 cities" in app.subtitle.cget("text") and "14 roads" in app.subtitle.cget("text"))
check("dropdowns are filled with the 9 city names", len(app.sidebar.find_from.cget("values")) == 9)
check("first dropdown default is the first city, 'To' is the last", app.sidebar.find_from.get() == "Alexandria" and app.sidebar.find_to.get() == "Suez")
check("results strip starts empty", app.results.status_label.cget("text") == "No route yet")

# ---- find route through the real buttons' handlers
app.sidebar.find_from.set("Alexandria"); app.sidebar.find_to.set("Suez")
app.sidebar.algorithm.set("BFS"); app.sidebar._find()
check("BFS: 350 km shown", app.results.distance_label.cget("text") == "350 km")
check("BFS: route highlighted on the map is Alexandria, Cairo, Suez", [app.graph.cities[i].name for i in app.canvas.route] == ["Alexandria", "Cairo", "Suez"])
check("BFS: status says Route found", app.results.status_label.cget("text") == "Route found")

app.sidebar.algorithm.set("DFS"); app.sidebar._find()
dfs_names = [app.graph.cities[i].name for i in app.canvas.route]
check("DFS: valid route that starts and ends correctly", dfs_names[0] == "Alexandria" and dfs_names[-1] == "Suez")
check("DFS: distance equals the sum of its roads", app.results.distance_label.cget("text") == f"{app.graph.path_distance(app.canvas.route):g} km")
check("DFS: strip names the algorithm", "DFS" in app.results.detail_label.cget("text"))
print("   DFS path:", dfs_names, app.results.distance_label.cget("text"))

app.sidebar.find_from.set("Giza"); app.sidebar.find_to.set("Giza"); app.sidebar._find()
check("start == goal shows a 1-city route of 0 km", app.results.distance_label.cget("text") == "0 km" and app.results.count_label.cget("text") == "1 city · 0 roads")

# ---- add city
app.sidebar.city_entry.insert(0, "Aswan"); app.sidebar._add_city()
check("Add city: city added", app.graph.get_city("Aswan") == 9)
check("Add city: entry cleared", app.sidebar.city_entry.get() == "")
check("Add city: subtitle and dropdowns updated", "10 cities" in app.subtitle.cget("text") and "Aswan" in app.sidebar.find_to.cget("values"))
check("Add city: old route cleared from the map", app.canvas.route == [])
aswan = app.graph.cities[9]
others = [c for c in app.graph.cities[:9]]
nearest = min(((aswan.x - c.x) ** 2 + (aswan.y - c.y) ** 2) ** 0.5 for c in others)
check("Add city: auto-placed in a free spot (>= 60 px from every city)", nearest >= 60)
check("Add city: placed inside the map limits", 20 <= aswan.x <= 740 and 30 <= aswan.y <= 420)

errors.clear()
app.sidebar.city_entry.insert(0, "Aswan"); app.sidebar._add_city()
check("Add city: duplicate rejected with a message", len(errors) == 1 and "Aswan" in errors[0] and len(app.graph.cities) == 10)
check("Add city: entry keeps the text after an error", app.sidebar.city_entry.get() == "Aswan")
app.sidebar.city_entry.delete(0, "end")
errors.clear(); app.sidebar.city_entry.insert(0, "   "); app.sidebar._add_city()
check("Add city: blank name rejected", len(errors) == 1 and len(app.graph.cities) == 10)
app.sidebar.city_entry.delete(0, "end")

# ---- add road
errors.clear()
app.sidebar.road_from.set("Cairo"); app.sidebar.road_to.set("Aswan"); app.sidebar.km_entry.insert(0, "880"); app.sidebar._add_road()
check("Add road: road added both ways", app.graph.cities[app.graph.get_city("Cairo")].neighbors.find(9).weight == 880 and app.graph.cities[9].neighbors.find(app.graph.get_city("Cairo")).weight == 880)
check("Add road: km entry cleared, roads count 15", app.sidebar.km_entry.get() == "" and "15 roads" in app.subtitle.cget("text"))
for label, a, b, km in [("not a number", "Cairo", "Giza", "abc"), ("empty km", "Cairo", "Giza", ""), ("zero km", "Cairo", "Giza", "0"),
                        ("negative km", "Cairo", "Giza", "-5"), ("same city", "Cairo", "Cairo", "10"), ("duplicate road", "Cairo", "Aswan", "5")]:
    errors.clear(); app.sidebar.road_from.set(a); app.sidebar.road_to.set(b)
    app.sidebar.km_entry.delete(0, "end"); app.sidebar.km_entry.insert(0, km); app.sidebar._add_road()
    check(f"Add road: {label} rejected with a message", len(errors) == 1)
app.sidebar.km_entry.delete(0, "end")
check("Add road: nothing was added by the rejected attempts", "15 roads" in app.subtitle.cget("text") and app.graph.cities[app.graph.get_city("Giza")].neighbors.find(app.graph.get_city("Cairo")).weight == 20)
app.sidebar.road_from.set("Giza"); app.sidebar.road_to.set("Tanta"); app.sidebar.km_entry.insert(0, "12,5"); app.sidebar._add_road()
check("Add road: decimal with comma accepted (12.5)", app.graph.cities[app.graph.get_city("Giza")].neighbors.find(app.graph.get_city("Tanta")).weight == 12.5)

app.sidebar.find_from.set("Alexandria"); app.sidebar.find_to.set("Aswan"); app.sidebar.algorithm.set("BFS"); app.sidebar._find()
check("Route to the new city works: Alexandria -> Aswan = 1100 km", app.results.distance_label.cget("text") == "1100 km")

# ---- no route: a city with no roads
app.sidebar.city_entry.insert(0, "Luxor"); app.sidebar._add_city()
app.sidebar.find_from.set("Cairo"); app.sidebar.find_to.set("Luxor"); app.sidebar._find()
check("No route: message shown", app.results.status_label.cget("text") == "No route found" and app.canvas.route == [])

# ---- dragging a city on the canvas (real mouse events)
cv = app.canvas; k = cv._scale(); g = app.graph
cairo = g.cities[g.get_city("Cairo")]
px, py = cv._screen_pos(cairo, k)
class Ev: pass
def ev(x, y): e = Ev(); e.x = int(x); e.y = int(y); return e
cairo_before = (cairo.x, cairo.y)
cv._on_press(ev(px + 3, py - 2)); cv._on_drag(ev(px + 83, py - 52)); cv._on_release(ev(px + 83, py - 52))
check("Drag: Cairo moved by about (+80, -50)", abs(cairo.x - (cairo_before[0] + 80)) <= 3 and abs(cairo.y - (cairo_before[1] - 50)) <= 3)
print("   Cairo is now at", cairo.x, cairo.y)
before = (cairo.x, cairo.y)
cv._on_press(ev(px + 3, py - 2)); cv._on_drag(ev(5000, 5000)); cv._on_release(ev(5000, 5000))
check("Drag: city cannot leave the map area", cairo.x <= 740 and cairo.y <= 420)
n_roads = app.count_roads()
cv._on_press(ev(1, 1)); cv._on_drag(ev(300, 300)); cv._on_release(ev(300, 300))
check("Press on empty space moves nothing", app.count_roads() == n_roads)
check("Dragging changed only x/y, roads untouched", cairo.neighbors.find(g.get_city("Giza")).weight == 20)
app.sidebar.find_from.set("Alexandria"); app.sidebar.find_to.set("Suez"); app.sidebar._find()
check("Route still found after dragging", app.results.distance_label.cget("text") == "350 km")

# ---- zoom and pan
class Wheel(Ev):
    def __init__(self, x, y, delta=0, num="??"): self.x = int(x); self.y = int(y); self.delta = delta; self.num = num
cv.reset_view(); app.update()
check("Zoom: starts at 100%, no pan", cv.zoom == 1.0 and cv.pan_x == 0 and cv.pan_y == 0)
giza = g.cities[g.get_city("Giza")]
def gap():
    (x1, y1), (x2, y2) = cv._screen_pos(cairo, k), cv._screen_pos(giza, k)
    return ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5
gap_before, xy_before = gap(), (cairo.x, cairo.y)
cv.zoom_from_center(2.0)
check("Zoom: 2x makes the distance between two cities 2x bigger", abs(gap() / gap_before - 2.0) < 0.01 and cv.zoom == 2.0)
check("Zoom: the saved data does not change (x, y of the city)", (cairo.x, cairo.y) == xy_before)
cv.reset_view()
cx, cy = cv._screen_pos(cairo, k)
cv.zoom_at(cx, cy, 2.0)
nx, ny = cv._screen_pos(cairo, k)
check("Zoom: the point under the mouse stays in place", abs(nx - cx) < 0.01 and abs(ny - cy) < 0.01)
for i in range(30): cv.zoom_at(cx, cy, 1.5)
check("Zoom: cannot go past the maximum", cv.zoom == cv.MAX_ZOOM)
for i in range(60): cv.zoom_at(cx, cy, 0.5)
check("Zoom: cannot go below the minimum", cv.zoom == cv.MIN_ZOOM)
cv.reset_view()
cv._on_wheel(Wheel(300, 200, delta=120)); up = cv.zoom
cv._on_wheel(Wheel(300, 200, delta=-120))
check("Wheel: one notch up zooms in, one notch down zooms back out", up > 1.1 and abs(cv.zoom - 1.0) < 0.001)
cv.reset_view(); cv._on_wheel(Wheel(300, 200, num=4)); up4 = cv.zoom; cv._on_wheel(Wheel(300, 200, num=5))
check("Wheel: Button-4 / Button-5 (older Linux Tk) also zoom", up4 > 1.1 and abs(cv.zoom - 1.0) < 0.001)
cv.reset_view(); app.update()
cv.event_generate("<MouseWheel>", x=300, y=200, delta=120); app.update()
check("Wheel: a real mouse-wheel event reaches the map", cv.zoom > 1.1)
cv.reset_view()
cv.zoom_from_center(2.0)
cv.zoom_in_button.invoke(); app.update()
check("Buttons: + zooms in", abs(cv.zoom - 2.5) < 0.001)
cv.zoom_out_button.invoke(); cv.zoom_out_button.invoke(); app.update()
check("Buttons: - zooms out", abs(cv.zoom - 1.6) < 0.001)
cv.pan_x = 77
cv.fit_button.invoke(); app.update()
check("Buttons: Fit goes back to 100% and clears the pan", cv.zoom == 1.0 and cv.pan_x == 0 and cv.pan_y == 0)

cairo_xy, roads_before = (cairo.x, cairo.y), app.count_roads()
cv._on_press(ev(5, 5)); cv._on_drag(ev(45, 35)); cv._on_release(ev(45, 35))
check("Pan: dragging empty space moves the whole map by the mouse movement", (cv.pan_x, cv.pan_y) == (40, 30))
check("Pan: only the view moved (x, y and roads are untouched)", (cairo.x, cairo.y) == cairo_xy and app.count_roads() == roads_before)
cv.reset_view()

cv.zoom_from_center(2.0); app.update()
px, py = cv._screen_pos(cairo, k)
check("Zoomed: clicking on a city finds it where it is drawn now", cv._city_at(ev(px, py)) == g.get_city("Cairo"))
cx0, cy0 = cairo.x, cairo.y
cv._on_press(ev(px + 2, py + 2)); cv._on_drag(ev(px + 102, py + 2)); cv._on_release(ev(px + 102, py + 2))
check("Zoomed: dragging a city by 100 screen pixels moves it by 100 / (2 * scale) map units",
      abs((cairo.x - cx0) - 100 / (2 * k)) <= 1 and cairo.y == cy0)
cairo.x, cairo.y = cx0, cy0
app.sidebar.find_from.set("Alexandria"); app.sidebar.find_to.set("Suez"); app.sidebar._find()
check("Zoomed: Find route keeps the zoom", cv.zoom == 2.0 and app.results.distance_label.cget("text") == "350 km")
cv.reset_view(); app.update()

# ---- save / load
tmp = tempfile.mkdtemp(); path = os.path.join(tmp, "mymap.json")
check("Save: file written", app.write_file(path) and os.path.exists(path))
check("Save: map name in the subtitle is the file name", "mymap" in app.subtitle.cget("text"))
with open(path) as f: saved = json.load(f)
check("Save: positions of dragged city saved", any(c["name"] == "Cairo" and (c["x"], c["y"]) == (cairo.x, cairo.y) for c in saved["cities"]))
app.new_map()
check("New map: empty graph, dropdowns show '(no cities)'", len(app.graph.cities) == 0 and app.sidebar.find_from.get() == sb.NO_CITIES and "0 cities" in app.subtitle.cget("text"))
errors.clear(); app.sidebar._find()
check("Find on an empty map: message, no crash", len(errors) == 1)
errors.clear(); app.sidebar._add_road()
check("Add road on an empty map: message, no crash", len(errors) == 1)
check("Load: file opens", app.open_file(path) and len(app.graph.cities) == 11)
cairo2 = app.graph.cities[app.graph.get_city("Cairo")]
check("Load: dragged position came back", (cairo2.x, cairo2.y) == (cairo.x, cairo.y))
bad = os.path.join(tmp, "bad.json")
with open(bad, "w") as f: f.write("not json {")
errors.clear(); ok = app.open_file(bad)
check("Load: broken file shows a message and keeps the current map", ok is False and len(errors) == 1 and len(app.graph.cities) == 11)
errors.clear(); ok = app.open_file(os.path.join(tmp, "missing.json"))
check("Load: missing file shows a message", ok is False and len(errors) == 1)

# ---- zoom together with adding / saving / loading (these change the number of cities, so they come last)
cv = app.canvas; k = cv._scale()
def visible(city):
    x, y = cv._screen_pos(city, k)
    return 0 <= x <= cv.winfo_width() and 0 <= y <= cv.winfo_height()
cv.zoom, cv.pan_x, cv.pan_y = 3.0, -5000.0, -5000.0       # looking at an empty far-away corner
app.sidebar.city_entry.insert(0, "Hurghada"); app.sidebar._add_city(); app.update()
check("Adding a city while zoomed far away brings the view back, so the new city is visible",
      cv.zoom == 1.0 and visible(app.graph.cities[-1]))
cv.zoom_from_center(2.0)
app.sidebar.city_entry.insert(0, "Dahab"); app.sidebar._add_city(); app.update()
check("Adding a city while zoomed in: the new city is visible", visible(app.graph.cities[-1]))
cv.reset_view(); cv.zoom_from_center(2.0)
app.write_file(os.path.join(tmp, "zoomsave.json"))
check("Saving the map keeps the current zoom", cv.zoom == 2.0)
cv.pan_x = 50
app.open_file(path)
check("Loading another map starts from the normal view", cv.zoom == 1.0 and cv.pan_x == 0)
cv.zoom_from_center(2.0); app.new_map()
check("New map starts from the normal view", cv.zoom == 1.0 and cv.pan_x == 0)

app.destroy()
print(f"\n{passed} passed, {failed} failed")

sys.exit(1 if failed else 0)