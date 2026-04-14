"""
Claude Prompt:
I'm building a two-page tkinter app for my Python search algorithm project.
Page 1: setup_page.py used for setup screen where the user selects graph source
(city graph or random graph) start/goal nodes, algorithm (BFS, DFS, IDDFS, Best-First, A*)
and mode (single run or batch compare). Has a Run button that switches to Page 2.

Page 2 — visualizer.py: Visualization screen with a canvas drawing the graph
and animating the search. Left = graph canvas. Right = open list widget +
per-node info (g, h, f, parent on click) + metrics summary panel.
Bottom = Play/Pause, Step, Restart, Speed slider. Includes a color legend.

app.py: Main tkinter app that initializes the window and handles switching
between Page 1 and Page 2.

Ensure to review the guidelines for the lab I have provided.

Additional feature: when Batch Compare radio button is selected, the Algorithm
selector section should hide automatically since batch runs all 5 algorithms.
When Single Run is selected it should reappear.
"""

# ui/setup_page.py
# Page 1 — Setup screen for selecting graph, algorithm, and mode

import tkinter as tk
from tkinter import ttk, messagebox

from data.city_graph    import load_city_graph
from data.random_graph  import generate_random_graph

COLORS_UI = {
    "bg":      "#F5F0E8",   # cream white
    "panel":   "#EDE8DC",   # slightly darker cream
    "text":    "#1e1e2e",   # dark text
    "subtext": "#6b7280",   # muted gray
    "accent":  "#60a5fa",   # soft blue — headings/accents
    "entry":   "#ffffff",   # white — input fields
    "border":  "#c9c0b0",   # warm gray — borders
}

class SetupPage(tk.Frame):
    def __init__(self, parent, on_run):
        super().__init__(parent, bg=COLORS_UI["bg"])
        self.on_run = on_run   # callback to switch to Page 2

        self._build_ui()

    def _build_ui(self):
        # ── Title ──────────────────────────────────────────────
        tk.Label(self, text="AI Search Algorithm Visualizer",
                 font=("Helvetica", 22, "bold"),
                 bg=COLORS_UI["bg"], fg=COLORS_UI["text"]).pack(pady=(40, 5))

        tk.Label(self, text="Configure your search below",
                 font=("Helvetica", 11),
                 bg=COLORS_UI["bg"], fg=COLORS_UI["subtext"]).pack(pady=(0, 30))

        # ── Main card ──────────────────────────────────────────
        card = tk.Frame(self, bg=COLORS_UI["panel"], padx=40, pady=30)
        card.pack(padx=100)

        # ── Graph source ───────────────────────────────────────
        self._section(card, "Graph Source")
        self.graph_var = tk.StringVar(value="city")
        row = tk.Frame(card, bg=COLORS_UI["panel"])
        row.pack(anchor="w", pady=(0, 15))
        tk.Radiobutton(row, text="City Graph (Kansas)",
                       variable=self.graph_var, value="city",
                       command=self._on_graph_change,
                       bg=COLORS_UI["panel"], fg=COLORS_UI["text"],
                       selectcolor=COLORS_UI["bg"],
                       activebackground=COLORS_UI["panel"]).pack(side="left", padx=(0,20))
        tk.Radiobutton(row, text="Random Graph",
                       variable=self.graph_var, value="random",
                       command=self._on_graph_change,
                       bg=COLORS_UI["panel"], fg=COLORS_UI["text"],
                       selectcolor=COLORS_UI["bg"],
                       activebackground=COLORS_UI["panel"]).pack(side="left")

        # ── City graph options ─────────────────────────────────
        self.city_frame = tk.Frame(card, bg=COLORS_UI["panel"])
        self.city_frame.pack(anchor="w", pady=(0, 10))

        self._label(self.city_frame, "Start City:")
        self.start_var = tk.StringVar()
        self.start_cb  = ttk.Combobox(self.city_frame,
                                      textvariable=self.start_var, width=20)
        self.start_cb.pack(side="left", padx=(0, 20))

        self._label(self.city_frame, "Goal City:")
        self.goal_var = tk.StringVar()
        self.goal_cb  = ttk.Combobox(self.city_frame,
                                     textvariable=self.goal_var, width=20)
        self.goal_cb.pack(side="left")

        # ── Random graph options ───────────────────────────────
        self.rand_frame = tk.Frame(card, bg=COLORS_UI["panel"])

        self._label(self.rand_frame, "Nodes (N):")
        self.n_var = tk.StringVar(value="20")
        tk.Entry(self.rand_frame, textvariable=self.n_var,
                 width=6, bg=COLORS_UI["entry"], fg=COLORS_UI["text"],
                 insertbackground="white").pack(side="left", padx=(0,15))

        self._label(self.rand_frame, "Branching Factor:")
        self.b_var = tk.StringVar(value="3")
        tk.Entry(self.rand_frame, textvariable=self.b_var,
                 width=6, bg=COLORS_UI["entry"], fg=COLORS_UI["text"],
                 insertbackground="white").pack(side="left", padx=(0,15))

        self._label(self.rand_frame, "Seed:")
        self.seed_var = tk.StringVar(value="42")
        tk.Entry(self.rand_frame, textvariable=self.seed_var,
                 width=6, bg=COLORS_UI["entry"], fg=COLORS_UI["text"],
                 insertbackground="white").pack(side="left", padx=(0,15))

        self._label(self.rand_frame, "Start Node:")
        self.rand_start_var = tk.StringVar(value="0")
        tk.Entry(self.rand_frame, textvariable=self.rand_start_var,
                 width=6, bg=COLORS_UI["entry"], fg=COLORS_UI["text"],
                 insertbackground="white").pack(side="left", padx=(0,15))

        self._label(self.rand_frame, "Goal Node:")
        self.rand_goal_var = tk.StringVar(value="19")
        tk.Entry(self.rand_frame, textvariable=self.rand_goal_var,
                 width=6, bg=COLORS_UI["entry"], fg=COLORS_UI["text"],
                 insertbackground="white").pack(side="left")

        # ── Algorithm ──────────────────────────────────────────
        self.algo_section_label = self._section(card, "Algorithm")
        self.algo_row = tk.Frame(card, bg=COLORS_UI["panel"])
        self.algo_row.pack(anchor="w", pady=(0, 15))
        self.algo_var = tk.StringVar(value="A*")
        self.algo_buttons = []   # ← store references here
        for algo in ["BFS", "DFS", "IDDFS", "Best-First", "A*"]:
            btn = tk.Radiobutton(self.algo_row, text=algo,
                                 variable=self.algo_var, value=algo,
                                 bg=COLORS_UI["panel"], fg=COLORS_UI["text"],
                                 selectcolor=COLORS_UI["bg"],
                                 activebackground=COLORS_UI["panel"])
            btn.pack(side="left", padx=(0,15))
            self.algo_buttons.append(btn)   # ← save each button

        # ── Mode ───────────────────────────────────────────────
        self._section(card, "Mode")
        self.mode_var = tk.StringVar(value="single")
        mode_row = tk.Frame(card, bg=COLORS_UI["panel"])
        mode_row.pack(anchor="w", pady=(0, 25))
        tk.Radiobutton(mode_row, text="Single Run",
                       variable=self.mode_var, value="single",
                       command=self._on_mode_change,        # ← add this
                       bg=COLORS_UI["panel"], fg=COLORS_UI["text"],
                       selectcolor=COLORS_UI["bg"],
                       activebackground=COLORS_UI["panel"]).pack(side="left", padx=(0,20))

        tk.Radiobutton(mode_row, text="Batch Compare (all algorithms)",
                       variable=self.mode_var, value="batch",
                       command=self._on_mode_change,        # ← add this
                       bg=COLORS_UI["panel"], fg=COLORS_UI["text"],
                       selectcolor=COLORS_UI["bg"],
                       activebackground=COLORS_UI["panel"]).pack(side="left")

        # ── Load city graph data ───────────────────────────────
        self._load_cities()
        self._on_graph_change()

        # ── Start button ─────────────────────────────────────────
        tk.Button(self, text="Start",
                  font=("Helvetica", 11, "bold"),
                  bg=COLORS_UI["accent"], fg=COLORS_UI["bg"],
                  activebackground="#74c7ec",
                  relief="flat", padx=20, pady=6,
                  command=self._on_run).pack(pady=20)

    # ── Helpers ───────────────────────────────────────────────

    def _section(self, parent, text):
        label = tk.Label(parent, text=text,
                         font=("Helvetica", 12, "bold"),
                         bg=COLORS_UI["panel"], fg=COLORS_UI["accent"])
        label.pack(anchor="w", pady=(10, 5))
        return label

    def _label(self, parent, text):
        tk.Label(parent, text=text,
                 bg=COLORS_UI["panel"], fg=COLORS_UI["text"],
                 font=("Helvetica", 10)).pack(side="left", padx=(0, 5))

    def _load_cities(self):
        graph = load_city_graph()
        cities = sorted(graph.nodes.keys())
        self.start_cb["values"] = cities
        self.goal_cb["values"]  = cities
        self.start_var.set("Wichita")
        self.goal_var.set("Topeka")

    def _on_graph_change(self):
        if self.graph_var.get() == "city":
            self.rand_frame.pack_forget()
            self.city_frame.pack(anchor="w", pady=(0, 10))
        else:
            self.city_frame.pack_forget()
            self.rand_frame.pack(anchor="w", pady=(0, 10))

    def _on_mode_change(self):
        if self.mode_var.get() == "batch":
            # Gray out and disable all algorithm buttons
            for btn in self.algo_buttons:
                btn.config(state="disabled", fg="#585b70")
            self.algo_section_label.config(fg="#585b70")
        else:
            # Re-enable and restore color
            for btn in self.algo_buttons:
                btn.config(state="normal", fg=COLORS_UI["text"])
            self.algo_section_label.config(fg=COLORS_UI["accent"])

    def _on_run(self):
        """Validate inputs and pass config to Page 2."""
        graph_type = self.graph_var.get()

        try:
            if graph_type == "city":
                graph = load_city_graph()
                start = self.start_var.get().strip()
                goal  = self.goal_var.get().strip()
                if start not in graph.nodes or goal not in graph.nodes:
                    messagebox.showerror("Error", "Invalid start or goal city.")
                    return
            else:
                n    = int(self.n_var.get())
                b    = int(self.b_var.get())
                seed = int(self.seed_var.get())
                graph = generate_random_graph(n=n, branching_factor=b, seed=seed)
                start = self.rand_start_var.get().strip()
                goal  = self.rand_goal_var.get().strip()
                if start not in graph.nodes or goal not in graph.nodes:
                    messagebox.showerror("Error",
                                         f"Node '{start}' or '{goal}' not in graph.")
                    return
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
            return

        config = {
            "graph":      graph,
            "graph_type": graph_type,
            "start":      start,
            "goal":       goal,
            "algorithm":  self.algo_var.get(),
            "mode":       self.mode_var.get()
        }
        self.on_run(config)