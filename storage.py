import json
from graph import CityGraph


def save_map(graph, filename):
    cities = []
    for city in graph.cities:
        cities.append({"name": city.name, "x": city.x, "y": city.y})

    # Every road is stored in two linked lists, but the file only needs it once.
    # So we only write a road from the city with the smaller index.
    routes = []
    for i in range(len(graph.cities)):
        curr = graph.cities[i].neighbors.head
        while curr:
            if curr.data > i:
                routes.append({
                    "from": graph.cities[i].name,
                    "to": graph.cities[curr.data].name,
                    "km": curr.weight
                })
            curr = curr.next

    with open(filename, "w", encoding="utf-8") as file:
        json.dump({"cities": cities, "routes": routes}, file, indent=2)


def load_map(filename):
    with open(filename, "r", encoding="utf-8") as file:
        data = json.load(file)          # bad JSON raises ValueError (JSONDecodeError)

    if not isinstance(data, dict) or "cities" not in data or "routes" not in data:
        raise ValueError("The file is not a valid map: it needs 'cities' and 'routes'")

    graph = CityGraph()
    for city in data["cities"]:
        if "name" not in city:
            raise ValueError("A city in the file has no name")
        graph.add_city(city["name"], city.get("x", 0), city.get("y", 0))

    for route in data["routes"]:
        if "from" not in route or "to" not in route or "km" not in route:
            raise ValueError("A road in the file needs 'from', 'to' and 'km'")
        graph.add_route(route["from"], route["to"], route["km"])

    return graph
