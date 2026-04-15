"""
Claude Prompt:
Build app.py as the main tkinter application that initializes the window
and handles switching between the setup page, visualizer page, and batch
results page. Routes to the correct page based on the mode selected by
the user on the setup screen. Color scheme uses a cream white background
with soft muted accent colors so it is easy on the eyes.

Code generated with Claude assistance.
"""

import tkinter as tk
from ui.setup_page import SetupPage

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AI Search Algorithm Visualizer")
        self.geometry("1200x750")
        self.resizable(True, True)

        # Container holds all pages
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.current_page = None
        self.show_setup()

    def show_setup(self):
        """Switch to Page 1 — Setup Screen."""
        if self.current_page:
            self.current_page.destroy()
        self.current_page = SetupPage(self.container, on_run=self.show_visualizer)
        self.current_page.pack(fill="both", expand=True)

    def show_visualizer(self, config):
        if self.current_page:
            self.current_page.destroy()

        if config["mode"] == "batch":
            # Route to batch results page
            from ui.batch_page import BatchPage
            self.current_page = BatchPage(self.container, config=config,
                                          on_back=self.show_setup)
        else:
            # Route to animation page
            from ui.visualizer import VisualizerPage
            self.current_page = VisualizerPage(self.container, config=config,
                                               on_back=self.show_setup)

        self.current_page.pack(fill="both", expand=True)


if __name__ == "__main__":
    app = App()
    app.mainloop()