# Source: https://www.geeksforgeeks.org/best-first-search-informed-search/

import heapq

def best_first(graph, start_name, goal_name):
    start = graph.get_node(start_name)
    goal  = graph.get_node(goal_name)
    if not start or not goal:
        return

    counter = 0  # tiebreaker — prevents Node comparison
    h_start = graph.heuristic(start_name, goal_name)
    frontier = [(h_start, counter, start, [start], 0)]
    explored = set()

    while frontier:
        h, _, node, path, cost = heapq.heappop(frontier)

        yield {
            "current":  node,
            "frontier": list(frontier),
            "explored": set(explored),
            "path":     path,
            "cost":     cost,
            "h":        h
        }

        if node.name == goal_name:
            return

        if node.name in explored:
            continue
        explored.add(node.name)

        for neighbor, weight in graph.neighbors(node.name):
            if neighbor.name not in explored:
                counter += 1
                h_n = graph.heuristic(neighbor.name, goal_name)
                heapq.heappush(frontier, (h_n, counter, neighbor,
                                          path + [neighbor], cost + weight))