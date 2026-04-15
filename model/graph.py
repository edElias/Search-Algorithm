"""
Claude Prompt:
Should I start with the graph model + loader, based on the assignment details and
structure that I'll be using?
Generated Node, Edge, and Graph classes with haversine distance for edge
weights, symmetric edge adding, and a heuristic method for informed search.
Class functions used where given my Claude, and written with assistance by Claude.
"""
import math

class Node:
    def __init__(self, name, lat, lon):
        self.name = name
        self.lat = lat
        self.lon = lon

    def __repr__(self):
        return f"Node({self.name})"
    def __hash__(self):
        return hash(self.name)
    def __eq__(self, other):
        return isinstance(other, Node) and self.name == other.name

class Edge:
    def __init__(self, from_node, to_node, weight):
        self.from_node = from_node
        self.to_node = to_node
        self.weight = weight

    def __repr__(self):
        return f"Edge({self.from_node.name} -> {self.to_node.name}, w={self.weight:2f})"
class Graph:
    def __init__(self):
        self.nodes = {}        # name -> Node
        self.edges = {}        # name -> list of Edge

    def add_node(self, node):
        self.nodes[node.name] = node
        if node.name not in self.edges:
            self.edges[node.name] = []

    def add_edge(self, name_a, name_b):
        """Adds a symmetric edge between two nodes using haversine distance as weight."""
        node_a = self.nodes.get(name_a)
        node_b = self.nodes.get(name_b)
        if not node_a or not node_b:
            return  # skip if either city isn't loaded yet
        # Prevent duplicate edges
        existing = [e.to_node.name for e in self.edges[name_a]]
        if name_b in existing:
            return  # edge already exists, skip
        weight = self._haversine(node_a, node_b)
        self.edges[name_a].append(Edge(node_a, node_b, weight))
        self.edges[name_b].append(Edge(node_b, node_a, weight))

    def add_edge_with_weight(self, name_a, name_b, weight):
        """Adds a symmetric edge with a manually specified weight."""
        node_a = self.nodes.get(name_a)
        node_b = self.nodes.get(name_b)
        if not node_a or not node_b:
            return

        # Prevent duplicates
        existing = [e.to_node.name for e in self.edges[name_a]]
        if name_b in existing:
            return

        self.edges[name_a].append(Edge(node_a, node_b, weight))
        self.edges[name_b].append(Edge(node_b, node_a, weight))

    def neighbors(self, name):
        """Returns list of (neighbor_node, weight) tuples."""
        return [(e.to_node, e.weight) for e in self.edges.get(name, [])]

    def get_node(self, name):
        return self.nodes.get(name)

    def heuristic(self, name_a, name_b):
        """Haversine distance — used by A* and Best-First as h(n)."""
        node_a = self.nodes.get(name_a)
        node_b = self.nodes.get(name_b)
        if not node_a or not node_b:
            return 0
        return self._haversine(node_a, node_b)

    @staticmethod
    def _haversine(node_a, node_b):
        """Straight-line distance in km between two lat/lon points."""
        R = 6371
        lat1, lon1 = math.radians(node_a.lat), math.radians(node_a.lon)
        lat2, lon2 = math.radians(node_b.lat), math.radians(node_b.lon)
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        return R * 2 * math.asin(math.sqrt(a))

    def __repr__(self):
        return f"Graph({len(self.nodes)} nodes, {sum(len(v) for v in self.edges.values())} edges)"
