
# AI Search Algorithm Visualizer

A Python application that implements, visualizes, and benchmarks five search algorithms
on a preset Kansas city graph and randomly generated weighted graphs.

## Algorithms Implemented
- Breadth-First Search (BFS)
- Depth-First Search (DFS)
- Iterative Deepening DFS (IDDFS)
- Greedy Best-First Search
- A* Search

## Project Structure

```
SearchAlgorithms/
├── data/
│   ├── city_graph.py       # Parses Kansas city graph from CSV and TXT
│   ├── random_graph.py     # Generates random weighted graphs
│   ├── coordinates.csv     # City coordinates (lat/lon)
│   └── Adjacencies.txt     # City adjacency list
├── logic/
│   ├── bfs.py              # Breadth-First Search
│   ├── dfs.py              # Depth-First Search
│   ├── iddfs.py            # Iterative Deepening DFS
│   ├── best_first.py       # Greedy Best-First Search
│   ├── astar.py            # A* Search
│   └── benchmarker.py      # Benchmarking harness
├── model/
│   └── graph.py            # Graph, Node, Edge data structures
├── ui/
│   ├── app.py              # Main tkinter app
│   ├── setup_page.py       # Page 1 — configuration screen
│   ├── visualizer.py       # Page 2 — live animation
│   └── batch_page.py       # Page 3 — batch compare results
├── tests/
│   └── validation.py       # Algorithm validation tests
├── outputs/
│   └── run_log.csv         # Single run metric logs
└── main.py                 # Entry point
```

## Requirements
```
pip install pygame matplotlib numpy networkx psutil
```

## How to Run

### Launch the application
```
python main.py
```

### Run validation tests
```
python tests/validation.py
```

## Usage Instructions

### Single Run Mode

1. Launch the application with `python main.py`
2. Select a graph source:
   - **City Graph (Kansas)** — loads preset Kansas city graph, select start and goal city from dropdowns
   - **Random Graph** — enter number of nodes (N), branching factor, seed, start node, and goal node
3. Select an algorithm (BFS, DFS, IDDFS, Best-First, A*)
4. Select **Single Run** mode
5. Click **Start**
6. The animation begins immediately showing:
   - Green = Start node
   - Red = Goal node
   - Amber = Current node being expanded
   - Blue = Frontier nodes
   - Gray = Explored/visited nodes
   - Purple = Final path
7. Use controls to **Pause**, **Rewind**, **Step**, or **Restart**
8. Click any node to see its g(n), h(n), f(n), and parent info
9. Metrics are automatically logged to `outputs/run_log.csv`

### Batch Compare Mode

1. Select a graph source
2. Select **Batch Compare (all algorithms)** mode
3. Click **Start**
4. If City Graph selected — runs all 5 algorithms on the Kansas graph, 5 repeats each
5. If Random Graph selected — runs all 5 algorithms on Easy/Medium/Hard complexity graphs
6. Results show:
   - Comparison table with mean ± std for time, memory, nodes expanded, path cost
   - Three bar charts: Wall-clock Time, Peak Memory, Nodes Expanded
   - Optimal algorithm marked with ✓


## Graph Sources

### City Graph (Kansas)

- 45 cities in southern Kansas
- Edge weights based on haversine distance between coordinates
- Symmetric adjacency (if A→B exists, B→A exists)


### Random Graph
- N nodes with random lat/lon coordinates
- Branching factor b using Poisson distribution
- Edge weights uniformly distributed [1, 10]
- Seed parameter ensures reproducibility

### Batch Complexity Settings
| Level  | Nodes | Branching Factor |
|--------|-------|-----------------|
| Easy   | 15    | 2               |
| Medium | 30    | 4               |
| Hard   | 60    | 6               |

## Metrics Collected
| Metric | Description |
|--------|-------------|
| Wall-clock time | Execution time using `time.perf_counter` |
| Peak memory | Measured using `tracemalloc` |
| Nodes expanded | Number of states yielded by algorithm |
| Path cost | Total edge weight of solution path |
| Path length | Number of nodes in solution |
| Solution depth | Number of hops from start to goal |

## Heuristic
Both informed algorithms (Best-First and A*) use **haversine distance** as the 
admissible heuristic — the straight-line distance between two geographic coordinates.
This never overestimates the true path cost, satisfying the admissibility requirement.

