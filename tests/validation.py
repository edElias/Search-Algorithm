# tests/validation.py
# Validation testing for all 5 algorithms on the Kansas city graph (Set 1)
# Tests that each algorithm returns a consistent path for known start/target pairs

from data.city_graph import load_city_graph
from logic.bfs        import bfs
from logic.dfs        import dfs
from logic.iddfs      import iddfs
from logic.best_first import best_first
from logic.astar      import astar

ALGORITHMS = {
    "BFS":        bfs,
    "DFS":        dfs,
    "IDDFS":      iddfs,
    "Best-First": best_first,
    "A*":         astar
}

# Known test pairs from Set 1 (Kansas city graph)
TEST_PAIRS = [
    ("Wichita",  "Topeka"),
    ("Abilene",  "Salina"),
    ("Anthony",  "Coldwater"),
    ("Kingman",  "Emporia"),
]

def run_test(graph, algo_name, start, goal):
    algo_fn    = ALGORITHMS[algo_name]
    last_state = None
    for state in algo_fn(graph, start, goal):
        last_state = state
    if last_state and last_state["path"][-1].name == goal:
        path = " -> ".join(n.name for n in last_state["path"])
        return f"✓  cost={last_state['cost']:.2f}  {path}"
    return "✗  No path found"

def run_validation():
    graph = load_city_graph()
    print(f"\n{'='*80}")
    print("  VALIDATION — Set 1 (Kansas City Graph)")
    print(f"{'='*80}")

    for start, goal in TEST_PAIRS:
        print(f"\n  {start} → {goal}")
        print(f"  {'-'*60}")
        for algo_name in ALGORITHMS:
            result = run_test(graph, algo_name, start, goal)
            print(f"  {algo_name:<12} {result}")

    print(f"\n{'='*80}\n")

if __name__ == "__main__":
    run_validation()