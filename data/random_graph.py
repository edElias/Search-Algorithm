"""
Claude Prompt:
Build random_graph.py to generate a random weighted graph with N nodes,
branching factor b using Poisson distribution, uniform edge weights [min, max],
and a seed for reproducibility. Nodes get random lat/lon coordinates so the
haversine heuristic still works.

Generates a random weighted graph.

Parameters:
    n: number of nodes
    branching_factor: expected number of neighbors per node (Poisson)
    weight_min: minimum edge weight
    weight_max maximum edge weight
    seed: integer seed for reproducibility

Code generated with Claude assistance.
"""
import random
import math
from model.graph import Graph, Node

def generate_random_graph(n=20, branching_factor=3,
                          weight_min=1, weight_max=10, seed=None):
    rng = random.Random(seed)

    graph = Graph()

    # --- Step 1: Create N nodes with random lat/lon coordinates ---
    # We give them fake lat/lon so the haversine heuristic still works
    for i in range(n):
        lat = rng.uniform(0, 100)
        lon = rng.uniform(0, 100)
        node = Node(str(i), lat, lon)
        graph.add_node(node)

    node_names = list(graph.nodes.keys())

    # --- Step 2: Connect nodes using Poisson-distributed branching factor ---
    for name in node_names:
        # Sample number of neighbors from Poisson distribution
        num_neighbors = _poisson(rng, branching_factor)
        num_neighbors = max(1, num_neighbors)   # at least 1 neighbor

        # Pick random neighbors (excluding self)
        candidates = [n for n in node_names if n != name]
        rng.shuffle(candidates)
        neighbors = candidates[:num_neighbors]

        for neighbor_name in neighbors:
            weight = round(rng.uniform(weight_min, weight_max), 2)
            graph.add_edge_with_weight(name, neighbor_name, weight)

    # Store metadata for benchmarker and visualizer
    graph.meta = {
        "type":             "random",
        "n":                n,
        "branching_factor": branching_factor,
        "weight_min":       weight_min,
        "weight_max":       weight_max,
        "seed":             seed
    }

    return graph


def _poisson(rng, lam):
    """
    Generates a Poisson-distributed random integer with mean lam.
    """
    l = math.exp(-lam)
    k = 0
    p = 1.0
    while p > l:
        k += 1
        p *= rng.random()
    return k - 1