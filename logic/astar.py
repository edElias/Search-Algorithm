# Source: https://www.geeksforgeeks.org/a-search-algorithm-in-python/
#Adapted to fit project graph model and generator pattern.
#Code generated with Claude assistance.

import heapq

def astar(graph, start_name, goal_name):
    start = graph.get_node(start_name)
    goal  = graph.get_node(goal_name)
    if not start or not goal:
        return

    counter = 0  # tiebreaker — prevents Node comparison
    g = 0
    h = graph.heuristic(start_name, goal_name)
    f = g + h

    frontier = [(f, counter, g, start, [start])]
    explored = set()

    while frontier:
        f, _, g, node, path = heapq.heappop(frontier)

        # First yield — show frontier BEFORE choosing this node
        yield {
            "current":  node,
            "frontier": list(frontier),
            "explored": set(explored),
            "path":     path,
            "cost":     g,
            "f":        f,
            "g":        g,
            "h":        f - g,
            "phase":    "selecting"
        }

        if node.name == goal_name:
            return

        if node.name in explored:
            continue
        explored.add(node.name)

        for neighbor, weight in graph.neighbors(node.name):
            if neighbor.name not in explored:
                counter += 1
                g_new = g + weight
                h_new = graph.heuristic(neighbor.name, goal_name)
                f_new = g_new + h_new
                heapq.heappush(frontier, (f_new, counter, g_new,
                                          neighbor, path + [neighbor]))
        # Second yield — show frontier AFTER expanding
        yield {
            "current":  node,
            "frontier": list(frontier),
            "explored": set(explored),
            "path":     path,
            "cost":     g,
            "f":        f,
            "g":        g,
            "h":        f - g,
            "phase":    "expanded"
        }