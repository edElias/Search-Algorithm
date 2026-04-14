"""
Claude prompt:
Build logic/benchmarker.py for my Python search algorithm project. This
should be logic only with no UI or pygame. It needs two modes. First is
a single run mode where I run one selected algorithm on one graph and
collect all the metrics for that run. Second is a batch compare mode
where I run all five algorithms BFS, DFS, IDDFS, Best-First, and A*
on the same graph, repeat each at least five times, then compute mean
and standard deviation for each metric and return both a comparison
table and a matplotlib bar chart.
For every run I need to track wall clock time using time.perf_counter,
peak memory using tracemalloc, number of nodes expanded by counting
how many times the generator yields, path cost from the final state,
path length based on the path, and solution depth.
Import and call all algorithms from the logic folder and make sure it
works with both the city graph in data/city_graph.py and the random
graph in data/random_graph.py while using the existing Graph model from
model/graph.py. Keep everything clean and separated with no UI logic at
all and return structured results that ui and main can easily use.
"""
import time
import tracemalloc
import statistics

from logic.bfs        import bfs
from logic.dfs        import dfs
from logic.iddfs      import iddfs
from logic.best_first import best_first
from logic.astar      import astar

# Maps algorithm names to their functions
ALGORITHMS = {
    "BFS":        bfs,
    "DFS":        dfs,
    "IDDFS":      iddfs,
    "Best-First": best_first,
    "A*":         astar
}

ALGO_NAMES = ["BFS", "DFS", "IDDFS", "Best-First", "A*"]

def run_once(algorithm_name, graph, start_name, goal_name):
    """
    Runs a single algorithm on a single graph and returns metrics.

    Returns a dict with:
        algorithm, time_s, memory_kb, nodes_expanded,
        path_cost, path_length, solution_depth, path
    """
    algo_fn = ALGORITHMS[algorithm_name]

    tracemalloc.start()
    t_start = time.perf_counter()

    # --- Run the algorithm, consuming all yielded states ---
    last_state    = None
    nodes_expanded = 0

    for state in algo_fn(graph, start_name, goal_name):
        last_state     = state
        nodes_expanded += 1

    t_end    = time.perf_counter()
    _, peak  = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    # --- Extract metrics from final state ---
    if last_state is None or last_state["path"][-1].name != goal_name:
        # No path found
        return {
            "algorithm":      algorithm_name,
            "time_s":         t_end - t_start,
            "memory_kb":      peak / 1024,
            "nodes_expanded": nodes_expanded,
            "path_cost":      None,
            "path_length":    None,
            "solution_depth": None,
            "path":           None
        }

    path = last_state["path"]

    return {
        "algorithm":      algorithm_name,
        "time_s":         round(t_end - t_start, 6),
        "memory_kb":      round(peak / 1024, 2),
        "nodes_expanded": nodes_expanded,
        "path_cost":      round(last_state["cost"], 2),
        "path_length":    len(path),
        "solution_depth": len(path) - 1,   # depth = hops from start to goal
        "path":           [n.name for n in path]
    }


def run_batch(graph_factory, start_goal_fn, algo_names=None,
              repeats=5, seeds=None):
    """
    graph_factory(seed) → Graph
    start_goal_fn(graph) → (start_name, goal_name)
    """
    if algo_names is None:
        algo_names = list(ALGORITHMS.keys())

    if seeds is None:
        import random
        seeds = [random.randint(1, 9999) for _ in range(repeats)]

    summaries = []

    for algo_name in algo_names:
        times, mems, expanded, costs = [], [], [], []
        n_solved = 0

        for seed in seeds:
            graph = graph_factory(seed)
            start, goal = start_goal_fn(graph)
            result = run_once(algo_name, graph, start, goal)

            if result["path_cost"] is not None:
                n_solved += 1
                times.append(result["time_s"] * 1000)   # convert to ms
                mems.append(result["memory_kb"])
                expanded.append(result["nodes_expanded"])
                costs.append(result["path_cost"])

        if not times:
            summaries.append({
                "algo": algo_name,
                "note": "no solved runs"
            })
            continue

        summaries.append({
            "algo":       algo_name,
            "n_solved":   n_solved,
            "seeds":      seeds,
            "time_mean":  round(statistics.mean(times), 4),
            "time_std":   round(statistics.stdev(times) if len(times) > 1 else 0, 4),
            "mem_mean":   round(statistics.mean(mems), 2),
            "mem_std":    round(statistics.stdev(mems) if len(mems) > 1 else 0, 2),
            "exp_mean":   round(statistics.mean(expanded), 1),
            "exp_std":    round(statistics.stdev(expanded) if len(expanded) > 1 else 0, 1),
            "cost_mean":  round(statistics.mean(costs), 4),
            "cost_std":   round(statistics.stdev(costs) if len(costs) > 1 else 0, 4),
        })

    # Tag optimality
    valid = [s for s in summaries if "cost_mean" in s]
    if valid:
        best_cost = min(s["cost_mean"] for s in valid)
        for s in summaries:
            if "cost_mean" in s:
                s["optimal"] = abs(s["cost_mean"] - best_cost) < 0.01

    return summaries


def run_complexity_suite(algo_names=None):
    """
    Runs batch across Easy/Medium/Hard random graph settings.
    Returns { "Easy": [...], "Medium": [...], "Hard": [...] }
    """
    from data.random_graph import generate_random_graph

    settings = {
        "Easy":   {"n": 15, "branching_factor": 2},
        "Medium": {"n": 30, "branching_factor": 4},
        "Hard":   {"n": 60, "branching_factor": 6},
    }

    all_results = {}

    for label, params in settings.items():
        def graph_factory(seed, p=params):
            return generate_random_graph(
                n=p["n"],
                branching_factor=p["branching_factor"],
                seed=seed
            )

        def start_goal_fn(graph):
            nodes = list(graph.nodes.keys())
            return nodes[0], nodes[-1]

        print(f"\n>>> Complexity: {label.upper()}")
        results = run_batch(graph_factory, start_goal_fn,
                            algo_names=algo_names, repeats=5)
        all_results[label] = results

    return all_results


def print_comparison_table(summaries_by_complexity):
    """Prints a formatted table to console."""
    for complexity, summaries in summaries_by_complexity.items():
        print(f"\n{'='*85}")
        print(f"  {complexity.upper()}")
        print(f"{'='*85}")
        print(f"{'Algo':<12} {'Solved':>6}  {'Time(ms)':>14}  "
              f"{'Mem(KB)':>12}  {'NodesExp':>12}  {'Cost':>12}  {'Optimal':>7}")
        print("-" * 85)
        for s in summaries:
            if "note" in s:
                print(f"{s['algo']:<12} {s['note']}")
                continue
            optimal = "✓" if s.get("optimal") else " "
            print(
                f"{s['algo']:<12} {s['n_solved']:>6}  "
                f"{s['time_mean']:>7.2f}±{s['time_std']:<5.2f}  "
                f"{s['mem_mean']:>6.2f}±{s['mem_std']:<4.2f}  "
                f"{s['exp_mean']:>6.1f}±{s['exp_std']:<4.1f}  "
                f"{s['cost_mean']:>6.2f}±{s['cost_std']:<4.2f}  "
                f"{optimal:>7}"
            )


def get_chart_data(all_results):
    metrics = ["time_mean", "mem_mean", "exp_mean"]
    labels  = ["Wall-clock Time (ms)", "Peak Memory (KB)", "Nodes Expanded"]

    complexities = list(all_results.keys())

    chart_data = {
        "complexities": complexities,
        "algorithms":   ALGO_NAMES,
        "metrics":      {}
    }

    for metric, label in zip(metrics, labels):
        std_key = metric.replace("mean", "std")
        chart_data["metrics"][label] = {
            complexity: {
                "means": [s.get(metric, 0) or 0 for s in summaries],
                "stds":  [s.get(std_key, 0) or 0 for s in summaries]
            }
            for complexity, summaries in all_results.items()
        }

    return chart_data