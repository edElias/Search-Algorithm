# Source: https://www.geeksforgeeks.org/iterative-deepening-searchids-iterative-deepening-depth-first-searchiddfs/
#Adapted to fit project graph model and generator pattern.
#Code generated with Claude assistance.

def iddfs(graph, start_name, goal_name):
    start = graph.get_node(start_name)
    goal  = graph.get_node(goal_name)
    if not start or not goal:
        return

    for depth in range(len(graph.nodes)):   # try depth 0, 1, 2 ... up to max nodes
        for state in _depth_limited(graph, start, goal_name, depth):
            yield state
            if state["path"][-1].name == goal_name:
                return                      # goal found, stop


def _depth_limited(graph, start_node, goal_name, limit):
    # Stack holds (node, path, cost, depth)
    stack = [(start_node, [start_node], 0, 0)]

    while stack:
        node, path, cost, depth = stack.pop()
        explored = {n.name for n in path}

        # First yield — show frontier BEFORE choosing this node
        yield {
            "current":  node,
            "frontier": [],
            "explored": explored,
            "path":     path,
            "cost":     cost,
            "phase":    "selecting"
        }

        if node.name == goal_name:
            return

        if depth >= limit:
            continue

        for neighbor, weight in graph.neighbors(node.name):
            if neighbor.name not in explored:
                stack.append((neighbor, path + [neighbor], cost + weight, depth + 1))

        # Second yield — show frontier AFTER expanding
        yield {
            "current":  node,
            "frontier": [],
            "explored": explored,
            "path":     path,
            "cost":     cost,
            "phase":    "expanded"
    }