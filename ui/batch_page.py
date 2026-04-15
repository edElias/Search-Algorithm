"""
Claude Prompt:
Build batch_page.py for my tkinter search algorithm project.
It should run all 5 algorithms (BFS, DFS, IDDFS, Best-First, A*)
on Easy, Medium, and Hard graph settings, with 5 runs each using
different seeds. Compute mean +- std, track n_solved, and include
an optimality marker.
Display a comparison table in tkinter and embed a matplotlib chart
with 3 subplots (Wall-clock Time, Peak Memory, Search Effort),
all with error bars and using a log scale.
Use run_complexity_suite and get_chart_data from logic/benchmarker.py.

Code generated with Claude assistance.
"""

# Page 3 — Batch Compare results with table and chart

import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

from logic.benchmarker import get_chart_data

COLORS_UI = {
    "bg":      "#F5F0E8",   # cream white
    "panel":   "#EDE8DC",   # slightly darker cream
    "text":    "#1e1e2e",   # dark text
    "subtext": "#6b7280",   # muted gray
    "accent":  "#60a5fa",   # soft blue — headings/accents
    "entry":   "#ffffff",   # white — input fields
    "border":  "#c9c0b0",   # warm gray — borders
}

ALGO_NAMES = ["BFS", "DFS", "IDDFS", "Best-First", "A*"]
BAR_COLORS = {"Easy": "#00B4CC", "Medium": "#E91E8C", "Hard": "#0C1F3F", "City Graph": "#00d4f0"}


class BatchPage(tk.Frame):
    def __init__(self, parent, config, on_back):
        super().__init__(parent, bg=COLORS_UI["bg"])
        self.config_data = config
        self.on_back     = on_back
        self.all_results = {}

        self._build_ui()
        self.after(100, self._run_batch)

    # ── UI Construction ───────────────────────────────────────

    def _build_ui(self):
        # ── Top bar ───────────────────────────────────────────
        top = tk.Frame(self, bg=COLORS_UI["panel"], pady=8)
        top.pack(fill="x")

        tk.Button(top, text="← Back",
                  bg=COLORS_UI["panel"], fg=COLORS_UI["text"],
                  relief="flat", font=("Helvetica", 10),
                  command=self.on_back).pack(side="left", padx=15)

        graph_type = self.config_data.get("graph_type", "random")
        subtitle   = "Easy / Medium / Hard" if graph_type == "random" else "City Graph"
        tk.Label(top, text=f"Batch Compare  |  {subtitle}",
                 font=("Helvetica", 13, "bold"),
                 bg=COLORS_UI["panel"],
                 fg=COLORS_UI["text"]).pack(side="left", padx=10)

        self.status_label = tk.Label(top, text="Running...",
                                     font=("Helvetica", 10),
                                     bg=COLORS_UI["panel"],
                                     fg=COLORS_UI["subtext"])
        self.status_label.pack(side="right", padx=15)

        # ── Table section ─────────────────────────────────────
        table_frame = tk.Frame(self, bg=COLORS_UI["panel"])
        table_frame.pack(fill="x", padx=15, pady=(10, 5))

        tk.Label(table_frame,
                 text="Comparison Table  (mean ± std)",
                 font=("Helvetica", 11, "bold"),
                 bg=COLORS_UI["panel"],
                 fg=COLORS_UI["accent"]).pack(anchor="w", padx=10, pady=(8, 4))

        # Scrollbar for table
        scroll = ttk.Scrollbar(table_frame, orient="vertical")
        scroll.pack(side="right", fill="y")

        cols = ("Algorithm", "Complexity", "Solved",
                "Time (ms)", "Memory (KB)", "Nodes Expanded",
                "Path Cost", "Optimal")

        self.tree = ttk.Treeview(table_frame, columns=cols,
                                 show="headings", height=12,
                                 yscrollcommand=scroll.set)
        scroll.config(command=self.tree.yview)

        col_widths = {
            "Algorithm":     100,
            "Complexity":    90,
            "Solved":        60,
            "Time (ms)":     130,
            "Memory (KB)":   130,
            "Nodes Expanded":130,
            "Path Cost":     130,
            "Optimal":       60
        }
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths[col], anchor="center")

        self.tree.pack(fill="x", padx=10, pady=(0, 8))

        # Style treeview
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                        background=COLORS_UI["panel"],
                        foreground=COLORS_UI["text"],
                        fieldbackground=COLORS_UI["panel"],
                        rowheight=22)
        style.configure("Treeview.Heading",
                        background=COLORS_UI["entry"],
                        foreground=COLORS_UI["accent"],
                        font=("Helvetica", 9, "bold"))
        style.map("Treeview",
                  background=[("selected", COLORS_UI["entry"])],
                  foreground=[("selected", COLORS_UI["text"])])

        # ── Chart section ─────────────────────────────────────
        self.chart_frame = tk.Frame(self, bg=COLORS_UI["bg"])
        self.chart_frame.pack(fill="both", expand=True,
                              padx=15, pady=(0, 10))

    # ── Batch Runner ──────────────────────────────────────────

    def _run_batch(self):
        selected_algos = self.config_data.get("algorithms", None)
        graph_type     = self.config_data.get("graph_type", "random")

        if graph_type == "city":
            self._run_batch_city(selected_algos)
        else:
            self._run_batch_suite(selected_algos)

        self.status_label.config(text="Done ✓")
        self._populate_table()
        self._draw_chart()


    def _run_batch_city(self, selected_algos):
        """Run all algorithms on the Kansas city graph, 5 repeats."""
        from logic.benchmarker import run_batch

        graph      = self.config_data["graph"]
        start_name = self.config_data["start"]
        goal_name  = self.config_data["goal"]

        self.status_label.config(text="Running city graph batch...")
        self.update()

        def graph_factory(seed):
            return graph   # same graph every time — city graph is fixed

        def start_goal_fn(g):
            return start_name, goal_name

        summaries = run_batch(graph_factory, start_goal_fn,
                              algo_names=selected_algos, repeats=5)

        # Tag optimality
        valid = [s for s in summaries if "cost_mean" in s]
        if valid:
            best_cost = min(s["cost_mean"] for s in valid)
            for s in summaries:
                if "cost_mean" in s:
                    s["optimal"] = abs(s["cost_mean"] - best_cost) < 0.01

        # Wrap in complexity format so table/chart code works the same
        self.all_results = {"City Graph": summaries}

    def _run_batch_suite(self, selected_algos):
        """Run all algorithms on Easy/Medium/Hard random graph suite."""
        from logic.benchmarker import run_complexity_suite, print_comparison_table

        complexities = ["Easy", "Medium", "Hard"]
        for c in complexities:
            self.status_label.config(text=f"Running {c}...")
            self.update()

        self.all_results = run_complexity_suite(algo_names=selected_algos)
        print_comparison_table(self.all_results)

    # ── Table Population ──────────────────────────────────────

    def _populate_table(self):
        """Fill treeview with mean ± std for each algorithm x complexity."""

        def fmt(mean, std):
            if mean is None:
                return "N/A"
            return f"{mean:.2f} ±{std:.2f}"

        for complexity, summaries in self.all_results.items():
            for s in summaries:
                if "note" in s:
                    # Algorithm found no solutions
                    self.tree.insert("", "end", values=(
                        s["algo"], complexity, "0",
                        "N/A", "N/A", "N/A", "N/A", " "
                    ))
                    continue

                optimal = "✓" if s.get("optimal") else " "
                self.tree.insert("", "end", values=(
                    s["algo"],
                    complexity,
                    s["n_solved"],
                    fmt(s["time_mean"], s["time_std"]),
                    fmt(s["mem_mean"],  s["mem_std"]),
                    fmt(s["exp_mean"],  s["exp_std"]),
                    fmt(s["cost_mean"], s["cost_std"]),
                    optimal
                ))

    # ── Chart Drawing ─────────────────────────────────────────

    def _draw_chart(self):
        """Embed 3 side-by-side bar charts into the tkinter window."""
        chart_data = get_chart_data(self.all_results)

        fig, axes = plt.subplots(1, 3, figsize=(14, 4))
        fig.patch.set_facecolor(COLORS_UI["bg"])

        metric_labels = list(chart_data["metrics"].keys())
        complexities  = chart_data["complexities"]
        algo_names    = chart_data["algorithms"]

        n_algos   = len(algo_names)
        x         = np.arange(n_algos)
        bar_width = 0.25
        offsets   = [-bar_width, 0, bar_width]

        for ax, metric_label in zip(axes, metric_labels):
            ax.set_facecolor(COLORS_UI["panel"])
            ax.set_title(metric_label,
                         color=COLORS_UI["text"],
                         fontsize=10,
                         fontweight="bold")
            ax.set_xticks(x)
            ax.set_xticklabels(algo_names,
                               color=COLORS_UI["text"],
                               fontsize=8)
            ax.tick_params(axis="y", colors=COLORS_UI["subtext"])
            ax.set_yscale("log")
            ax.grid(axis="y",
                    color=COLORS_UI["entry"],
                    linestyle="--",
                    alpha=0.5)
            for spine in ax.spines.values():
                spine.set_edgecolor(COLORS_UI["entry"])

            for i, complexity in enumerate(complexities):
                data  = chart_data["metrics"][metric_label][complexity]
                means = data["means"]
                stds  = data["stds"]

                # Replace None/0 with small value so log scale doesn't crash
                means = [m if m and m > 0 else 0.001 for m in means]
                stds  = [s if s else 0 for s in stds]

                ax.bar(x + offsets[i], means, bar_width,
                       label=complexity,
                       color=BAR_COLORS[complexity],
                       yerr=stds,
                       capsize=3,
                       error_kw={"ecolor": COLORS_UI["text"], "alpha": 0.6})

            ax.legend(fontsize=8,
                      facecolor=COLORS_UI["entry"],
                      labelcolor=COLORS_UI["text"],
                      edgecolor="#585b70")

        plt.tight_layout(pad=2.0)

        # Embed into tkinter frame
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)