import os

from graph import CityGraph
from storage import load_map
from gui.app import App

SAMPLE_MAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "sample_map.json")


def main():
    if os.path.exists(SAMPLE_MAP):
        graph = load_map(SAMPLE_MAP)
        name = "Egypt sample map"
    else:
        graph = CityGraph()
        name = "Untitled map"
    App(graph, name).mainloop()


if __name__ == "__main__":
    main()