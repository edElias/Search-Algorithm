
"""
Claude Prompt:
Build city_graph.py to parse the two provided data files into a Graph object.
Load coordinates.csv to create Node objects with name, lat, lon.
Load Adjacencies.txt where each line has one city followed by its neighbors.
Add symmetric edges between all adjacent cities using haversine distance as weight.
"""

import csv
import os
from model.graph import Graph, Node

def load_city_graph():
    graph = Graph()
    base = os.path.dirname(__file__)

    # 1. Load nodes from coordinates.csv
    coords_path = os.path.join(base, "coordinates.csv")
    with open(coords_path, "r") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) < 3:
                continue
            name = row[0].strip()
            try:
                lat, lon = float(row[1]), float(row[2])
                graph.add_node(Node(name, lat, lon))
            except ValueError:
                continue  # skip header or bad rows

    # 2. Load edges from Adjacencies.txt (symmetric)
    adj_path = os.path.join(base, "Adjacencies.txt")
    with open(adj_path, "r") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) < 2:
                continue          # skip blank lines
            source = parts[0]     # first city on the line
            for neighbor in parts[1:]:  # every other city on that line
                graph.add_edge(source, neighbor)

    return graph