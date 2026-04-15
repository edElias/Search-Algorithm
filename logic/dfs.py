# Source: https://www.freecodecamp.org/news/graph-algorithms-in-python-bfs-dfs-and-beyond/
#Adapted to fit project graph model and generator pattern.
#Code generated with Claude assistance.

def dfs(graph, start_name, goal_name):
    start = graph.get_node(start_name)
    goal  = graph.get_node(goal_name)
    if not start or not goal:
        return

    frontier = [(start, [start], 0)]  # stack — same structure as BFS
    explored = set()

    while frontier:
        node, path, cost = frontier.pop()

        # First yield — before choosing
        yield {
            "current":  node,
            "frontier": list(frontier),
            "explored": set(explored),
            "path":     path,
            "cost":     cost,
            "phase":    "selecting"
        }

        if node.name == goal_name:
            return

        if node.name in explored:
            continue
        explored.add(node.name)

        for neighbor, weight in graph.neighbors(node.name):
            if neighbor.name not in explored:
                frontier.append((neighbor, path + [neighbor], cost + weight))

        # Second yield — after expanding
        yield {
            "current":  node,
            "frontier": list(frontier),
            "explored": set(explored),
            "path":     path,
            "cost":     cost,
            "phase":    "expanded"
        }