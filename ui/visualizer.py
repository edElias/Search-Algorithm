"""
Claude Prompt:
Build visualizer.py as Page 2 of the tkinter app.
The left side should be a canvas that draws the
graph and animates the search step by step. The
right side should have three sections: a node info
panel that shows g(n), h(n), f(n), and parent, which
updates automatically during autoplay and also when
a node is clicked, an open list panel that shows
the frontier ordering so it’s clear why the next
node is being picked, and a metrics summary panel.
At the bottom include controls for Restart, Rewind,
Pause, and Step, add a speed slider too. Also add
a color legend at the bottom. The animation should
start automatically when the page loads. Use a clean
cream-white background with soft muted colors: green for
start, red for goal, amber for the current node, blue for
the frontier, gray for explored nodes, and purple for the final path.

Code generated with Claude assistance.
"""

import tkinter as tk
import math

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

# ── Color scheme ──────────────────────────────────────────────
COLORS = {
    "bg":       "#F5F0E8",   # cream white — main background
    "panel":    "#EDE8DC",   # slightly darker cream — panels
    "start":    "#4ade80",   # soft green — start
    "goal":     "#f87171",   # soft red — goal
    "current":  "#fbbf24",   # soft amber — current node
    "frontier": "#60a5fa",   # soft blue — frontier
    "explored": "#9ca3af",   # muted gray — visited
    "path":     "#c084fc",   # soft purple — path
    "edge":     "#c9c0b0",   # warm gray — edges
    "node":     "#d4cdc0",   # warm beige — unvisited
    "text":     "#1e1e2e",   # dark — text
    "subtext":  "#6b7280",   # muted gray — secondary text
}

NODE_RADIUS = 18


class VisualizerPage(tk.Frame):
    def __init__(self, parent, config, on_back):
        super().__init__(parent, bg=COLORS["bg"])
        self.config_data = config
        self.on_back     = on_back

        self.graph      = config["graph"]
        self.start_name = config["start"]
        self.goal_name  = config["goal"]
        self.algo_name  = config["algorithm"]
        self.mode       = config["mode"]

        self.steps      = []       # all yielded states
        self.step_index = 0
        self.playing    = False
        self.after_id   = None
        self.positions  = {}       # node name → (x, y) canvas coords

        self._build_ui()
        self._load_steps()
        self.canvas.bind("<Configure>", self._on_canvas_ready)

    def _on_canvas_ready(self, event):
        """Called once the canvas has its real size — compute layout and start."""
        # Unbind so this only fires once
        self.canvas.unbind("<Configure>")
        self._compute_layout()
        self._update_step()
        self._toggle_play()
        # ── UI Construction ───────────────────────────────────────

    def _build_ui(self):
        # ── Top bar ───────────────────────────────────────────
        top = tk.Frame(self, bg=COLORS["panel"], pady=8)
        top.pack(fill="x")

        tk.Button(top, text="← Back",
                  bg=COLORS["panel"], fg=COLORS["text"],
                  relief="flat", font=("Helvetica", 10),
                  command=self._go_back).pack(side="left", padx=15)

        tk.Label(top,
                 text=f"{self.algo_name}  |  {self.start_name} → {self.goal_name}",
                 font=("Helvetica", 13, "bold"),
                 bg=COLORS["panel"], fg=COLORS["text"]).pack(side="left", padx=10)

        # ── Main area ─────────────────────────────────────────
        main = tk.Frame(self, bg=COLORS["bg"])
        main.pack(fill="both", expand=True)

        # Left — canvas
        self.canvas = tk.Canvas(main, bg=COLORS["bg"],
                                highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        self.canvas.bind("<Button-1>", self._on_canvas_click)

        # Right — info panel
        right = tk.Frame(main, bg=COLORS["panel"], width=280)
        right.pack(side="right", fill="y", padx=(0,10), pady=10)
        right.pack_propagate(False)
        self._build_right_panel(right)

        # Bottom — controls
        self._build_controls()

        # Legend
        self._build_legend()

    def _build_right_panel(self, parent):
        # Node info
        tk.Label(parent, text="Node Info",
                 font=("Helvetica", 11, "bold"),
                 bg=COLORS["panel"], fg="#60a5fa").pack(anchor="w", padx=10, pady=(10,2))

        self.info_text = tk.Text(parent, height=7, width=30,
                                 bg="#ffffff", fg=COLORS["text"],
                                 font=("Courier", 9), relief="flat",
                                 state="disabled")
        self.info_text.pack(padx=10, pady=(0,10), fill="x")

        # Open list
        tk.Label(parent, text="Open List (Frontier)",
                 font=("Helvetica", 11, "bold"),
                 bg=COLORS["panel"], fg="#60a5fa").pack(anchor="w", padx=10, pady=(0,2))

        self.frontier_list = tk.Listbox(parent, height=10,
                                        bg="#ffffff", fg=COLORS["text"],
                                        font=("Courier", 9),
                                        selectbackground="#60a5fa",
                                        relief="flat")
        self.frontier_list.pack(padx=10, pady=(0,10), fill="x")

        # Metrics
        tk.Label(parent, text="Metrics",
                 font=("Helvetica", 11, "bold"),
                 bg=COLORS["panel"], fg="#60a5fa").pack(anchor="w", padx=10, pady=(0,2))

        self.metrics_text = tk.Text(parent, height=10, width=30,
                                    bg="#ffffff", fg=COLORS["text"],
                                    font=("Courier", 9), relief="flat",
                                    state="disabled")
        self.metrics_text.pack(padx=10, pady=(0,10), fill="x")

    def _build_controls(self):
        bar = tk.Frame(self, bg=COLORS["panel"], pady=8)
        bar.pack(fill="x", side="bottom")

        tk.Button(bar, text="⏮ Restart",
                  bg="#c9c0b0", fg=COLORS["text"],
                  relief="flat", font=("Helvetica", 10),
                  command=self._restart).pack(side="left", padx=10)

        tk.Button(bar, text="◀ Rewind",
                  bg="#c9c0b0", fg=COLORS["text"],
                  relief="flat", font=("Helvetica", 10),
                  command=self._rewind).pack(side="left", padx=5)

        self.play_btn = tk.Button(bar, text="⏸ Pause",
                                  bg="#60a5fa", fg="#ffffff",
                                  relief="flat", font=("Helvetica", 10, "bold"),
                                  command=self._toggle_play)
        self.play_btn.pack(side="left", padx=5)

        tk.Button(bar, text="▶ Step",
                  bg="#c9c0b0", fg=COLORS["text"],
                  relief="flat", font=("Helvetica", 10),
                  command=self._step).pack(side="left", padx=5)

        tk.Label(bar, text="Speed:",
                 bg=COLORS["panel"], fg=COLORS["text"],
                 font=("Helvetica", 10)).pack(side="left", padx=(20,5))

        self.speed_var = tk.IntVar(value=800)
        tk.Scale(bar, from_=100, to=1000,
                 orient="horizontal", variable=self.speed_var,
                 bg=COLORS["panel"], fg=COLORS["text"],
                 highlightthickness=0, troughcolor="#c9c0b0",
                 length=150, label="ms/step").pack(side="left")

        self.step_label = tk.Label(bar, text="Step: 0 / 0",
                                   bg=COLORS["panel"], fg=COLORS["subtext"],
                                   font=("Helvetica", 10))
        self.step_label.pack(side="right", padx=15)

    def _build_legend(self):
        leg = tk.Frame(self, bg=COLORS["panel"], pady=5)
        leg.pack(fill="x", side="bottom")

        tk.Label(leg, text="Legend:",
                 bg=COLORS["panel"], fg=COLORS["subtext"],
                 font=("Helvetica", 9, "bold")).pack(side="left", padx=(10,8))

        items = [
            ("Start",    COLORS["start"]),
            ("Goal",     COLORS["goal"]),
            ("Current",  COLORS["current"]),
            ("Frontier", COLORS["frontier"]),
            ("Explored", COLORS["explored"]),
            ("Path",     COLORS["path"]),
        ]
        for label, color in items:
            dot = tk.Canvas(leg, width=12, height=12,
                            bg=COLORS["panel"], highlightthickness=0)
            dot.create_oval(1, 1, 11, 11, fill=color, outline="")
            dot.pack(side="left", padx=(0,3))
            tk.Label(leg, text=label,
                     bg=COLORS["panel"], fg=COLORS["subtext"],
                     font=("Helvetica", 9)).pack(side="left", padx=(0,12))

    # ── Layout ────────────────────────────────────────────────

    def _compute_layout(self):
        """Assign (x,y) canvas positions to each node."""
        nodes = list(self.graph.nodes.values())
        n     = len(nodes)
        self.update_idletasks()
        W = self.canvas.winfo_width()  or 800
        H = self.canvas.winfo_height() or 600

        graph_type = self.config_data.get("graph_type", "random")

        if graph_type == "city":
            # Use real lat/lon scaled to canvas
            lats = [node.lat for node in nodes]
            lons = [node.lon for node in nodes]
            min_lat, max_lat = min(lats), max(lats)
            min_lon, max_lon = min(lons), max(lons)
            pad = 60
            for node in nodes:
                # Flip lat so north is up
                x = pad + (node.lon - min_lon) / (max_lon - min_lon + 1e-9) * (W - 2*pad)
                y = pad + (max_lat - node.lat) / (max_lat - min_lat + 1e-9) * (H - 2*pad)
                self.positions[node.name] = (x, y)
        else:
            # Circular layout for random graph
            cx, cy = W / 2, H / 2
            radius = min(W, H) / 2 - 60
            for i, node in enumerate(nodes):
                angle = 2 * math.pi * i / n
                x = cx + radius * math.cos(angle)
                y = cy + radius * math.sin(angle)
                self.positions[node.name] = (x, y)

    def _load_steps(self):
        """Run algorithm and collect all yielded states."""
        algo_fn    = ALGORITHMS[self.algo_name]
        self.steps = list(algo_fn(self.graph, self.start_name, self.goal_name))

    # ── Drawing ───────────────────────────────────────────────

    def _draw_graph(self, state=None):
        """Redraw the entire graph canvas."""
        self.canvas.delete("all")
        self._compute_layout()

        current_names  = set()
        frontier_names = set()
        explored_names = set()
        path_names     = set()

        if state:
            current_names  = {state["current"].name}
            phase          = state.get("phase", "expanded")
            frontier_names = set()
            for item in state["frontier"]:
                if isinstance(item, tuple):
                    if len(item) == 5:
                        f, _, g, node, path = item
                        if hasattr(node, "name"):
                            frontier_names.add(node.name)
                    elif len(item) == 3:
                        node, path, cost = item
                        if hasattr(node, "name"):
                            frontier_names.add(node.name)
                    elif len(item) == 2:
                        node = item[1]
                        if hasattr(node, "name"):
                            frontier_names.add(node.name)
                elif hasattr(item, "name"):
                    frontier_names.add(item.name)
            explored_names = {n for n in state["explored"]}
            path_names     = {n.name for n in state["path"]}

        # Draw edges first
        drawn_edges = set()
        for name, edges in self.graph.edges.items():
            for edge in edges:
                key = tuple(sorted([name, edge.to_node.name]))
                if key in drawn_edges:
                    continue
                drawn_edges.add(key)
                if name in self.positions and edge.to_node.name in self.positions:
                    x1, y1 = self.positions[name]
                    x2, y2 = self.positions[edge.to_node.name]
                    # Highlight path edges
                    color = COLORS["path"] if (name in path_names and
                                               edge.to_node.name in path_names) else COLORS["edge"]
                    width = 3 if color == COLORS["path"] else 1
                    self.canvas.create_line(x1, y1, x2, y2,
                                            fill=color, width=width)
                    # Edge weight label
                    mx, my = (x1+x2)/2, (y1+y2)/2
                    self.canvas.create_text(mx, my,
                                            text=f"{edge.weight:.1f}",
                                            fill=COLORS["subtext"],
                                            font=("Helvetica", 7))

        # Draw nodes
        for name, (x, y) in self.positions.items():
            r = NODE_RADIUS
            if name == self.start_name:
                color = COLORS["start"]
            elif name == self.goal_name:
                color = COLORS["goal"]
            elif name in current_names:
                # If selecting phase show as frontier, if expanded show as current
                color = COLORS["frontier"] if phase == "selecting" else COLORS["current"]
            elif name in frontier_names:
                color = COLORS["frontier"]
            elif name in explored_names:
                color = COLORS["explored"]
            else:
                color = COLORS["node"]

            self.canvas.create_oval(x-r, y-r, x+r, y+r,
                                    fill=color, outline="#cdd6f4", width=1)
            self.canvas.create_text(x, y, text=name,
                                    fill="#1e1e2e",
                                    font=("Helvetica", 7, "bold"))

    # ── Step Logic ────────────────────────────────────────────

    def _update_step(self):
        """Render current step onto canvas and panels."""
        if not self.steps:
            return

        idx   = min(self.step_index, len(self.steps) - 1)
        state = self.steps[idx]

        self._draw_graph(state)
        self._update_frontier_list(state)
        self._update_metrics(state, idx)
        self._update_node_info(state["current"].name, state)  # ← auto update node info

        self.step_label.config(
            text=f"Step: {idx + 1} / {len(self.steps)}")

    def _update_frontier_list(self, state):
        self.frontier_list.delete(0, "end")
        for item in state["frontier"]:
            if len(item) == 5:
                # A* frontier with counter: (f, counter, g, node, path)
                f, _, g, node, path = item
                if hasattr(node, "name"):
                    self.frontier_list.insert("end",f"{node.name}  f={f:.2f}  g={g:.2f}")
            if isinstance(item, tuple):
                if len(item) == 4:
                    # A* frontier: (f, g, node, path)
                    f, g, node, path = item
                    if hasattr(node, "name"):
                        self.frontier_list.insert("end",
                                                  f"{node.name}  f={f:.2f}  g={g:.2f}")
                elif len(item) == 3:
                    # BFS/DFS frontier: (node, path, cost)
                    node, path, cost = item
                    if hasattr(node, "name"):
                        self.frontier_list.insert("end",
                                                  f"{node.name}  cost={cost:.2f}")
                elif len(item) == 2:
                    # Best-First frontier: (h, node, ...)
                    node = item[1]
                    priority = item[0]
                    if hasattr(node, "name"):
                        self.frontier_list.insert("end",
                                                  f"{node.name}  h={priority:.2f}")
            elif hasattr(item, "name"):
                self.frontier_list.insert("end", item.name)

    def _update_metrics(self, state, idx):
        path      = state["path"]
        path_cost = state["cost"]

        # g, h, f for current node
        current = state["current"]
        g = path_cost
        h = self.graph.heuristic(current.name, self.goal_name)
        f = g + h

        text = (
            f"Step:     {idx + 1}\n"
            f"Current:  {current.name}\n"
            f"g(n):     {g:.2f}\n"
            f"h(n):     {h:.2f}\n"
            f"f(n):     {f:.2f}\n"
            f"Path len: {len(path)}\n"
            f"Cost:     {path_cost:.2f}\n"
            f"Depth:    {len(path) - 1}\n"
        )
        self._set_text(self.metrics_text, text)

    def _update_node_info(self, name, state):
        """Update node info panel for a given node name."""
        node = self.graph.get_node(name)
        if not node:
            return

        # Find g(n) for this node by checking if it's in the current path
        path_names = [n.name for n in state["path"]]
        if name in path_names:
            # Calculate g by summing path cost up to this node
            g = round(state["cost"], 2) if name == state["current"].name else "—"
        else:
            g = "—"

        h      = self.graph.heuristic(name, self.goal_name)
        f = round(state["cost"] + h, 2) if isinstance(g, float) else "—"
        parent = state["path"][-2].name if len(state["path"]) >= 2 else "None"

        info = (
            f"Node:   {name}\n"
            f"Lat:    {node.lat:.4f}\n"
            f"Lon:    {node.lon:.4f}\n"
            f"g(n):   {g}\n"
            f"h(n):   {h:.2f}\n"
            f"f(n):   {f}\n"
            f"Parent: {parent}\n"
        )
        self._set_text(self.info_text, info)


    def _on_canvas_click(self, event):
        """Show per-node info when user clicks a node."""
        for name, (x, y) in self.positions.items():
            if abs(event.x - x) <= NODE_RADIUS and abs(event.y - y) <= NODE_RADIUS:
                # Get current state
                state = self.steps[min(self.step_index, len(self.steps) - 1)]
                self._update_node_info(name, state)
                break

    def _set_text(self, widget, text):
        widget.config(state="normal")
        widget.delete("1.0", "end")
        widget.insert("end", text)
        widget.config(state="disabled")

    # ── Controls ──────────────────────────────────────────────

    def _toggle_play(self):
        self.playing = not self.playing
        self.play_btn.config(text="⏸ Pause" if self.playing else "▶ Play")
        if self.playing:
            self._auto_step()

    def _auto_step(self):
        if not self.playing:
            return
        if self.step_index < len(self.steps) - 1:
            self.step_index += 1
            self._update_step()
            self.after_id = self.after(self.speed_var.get(), self._auto_step)
        else:
            self.playing = False
            self.play_btn.config(text="▶ Play")
            self._log_metrics()

    def _step(self):
        if self.step_index < len(self.steps) - 1:
            self.step_index += 1
            self._update_step()

    def _rewind(self):
        if self.step_index > 0:
            self.step_index -= 1
            self._update_step()

    def _restart(self):
        self.playing   = False
        self.step_index = 0
        self.play_btn.config(text="▶ Play")
        if self.after_id:
            self.after_cancel(self.after_id)
        self._update_step()

    def _go_back(self):
        self.playing = False
        if self.after_id:
            self.after_cancel(self.after_id)
        self.on_back()

    def _log_metrics(self):
        """Write final run metrics to outputs/run_log.csv after animation completes."""
        import csv
        import os
        from datetime import datetime
        from logic.benchmarker import run_once

        # Run once more to get clean metrics
        result = run_once(self.algo_name, self.graph,
                          self.start_name, self.goal_name)

        os.makedirs("outputs", exist_ok=True)
        log_path  = "outputs/run_log.csv"
        file_exists = os.path.exists(log_path)

        with open(log_path, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "timestamp", "algorithm", "graph_type",
                "start", "goal", "time_s", "memory_kb",
                "nodes_expanded", "path_cost", "path_length",
                "solution_depth", "path"
            ])
            if not file_exists:
                writer.writeheader()   # write header only once

            writer.writerow({
                "timestamp":      datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "algorithm":      self.algo_name,
                "graph_type":     self.config_data.get("graph_type", "unknown"),
                "start":          self.start_name,
                "goal":           self.goal_name,
                "time_s":         result["time_s"],
                "memory_kb":      result["memory_kb"],
                "nodes_expanded": result["nodes_expanded"],
                "path_cost":      result["path_cost"],
                "path_length":    result["path_length"],
                "solution_depth": result["solution_depth"],
                "path":           " -> ".join(result["path"]) if result["path"] else "None"
            })
