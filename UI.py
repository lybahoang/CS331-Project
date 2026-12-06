"""
Interactive grid map for robot path-planning experiments.

Coordinates are (row, column): row    = 0 .. UserInterface.row-1    (top to bottom),
                               column = 0 .. UserInterface.column-1 (left to right).
The origin (0, 0) is the top-left cell.

Run:  python grid_map.py
Requires only the Python standard library (tkinter).
"""

import math
import tkinter as tk
from tkinter import ttk, messagebox
from include.Map import Map
from include.Selection import Selection


# --------------------------------------------------------------------------
# Interactive GUI
# --------------------------------------------------------------------------
SUBSCRIPTS = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")

CELL = 50                      # pixel size of one square
COLOR_BG = "white"
COLOR_GRID = "black"
COLOR_ROBOT = "blue"
COLOR_PICKUP = "green"
COLOR_BLOCKED = "#404040"      # dark gray
DEFAULT_ROWS = 5
DEFAULT_COLUMNS = 5
ALGORITHMS = ["BFS", "DFS", "UCS", "Greedy", "A*"]
MODES = [("Cost", "number"), ("Robot start", "robot"),
         ("Pickup location", "pickup"), ("Blocked", "blocked"),
         ("Erase", "erase")]


class UserInterface:
    def __init__(self, row=DEFAULT_ROWS, column=DEFAULT_COLUMNS, on_submit1=None):   # number of rows / columns
        self.row, self.column = row, column
        self.on_submit1 = on_submit1

        # cell contents (a cell holds at most one of these)
        self.numbers = {}      # (row, col) -> int
        self.robots = {}       # (row, col) -> robot number (1, 2, ...)
        self.pickups = {}      # (row, col) -> letter 'A', 'B', ...
        self.blocked = set()

        self._entry = None     # (Entry widget, pos, StringVar) while typing
        self.map = None        # the Map object created on Submit
        self.selection = None  # (algorithm, robot number, goal letter)

        self.root = tk.Tk()
        self.root.title("Module 1: Robot Path Planning")
        self._build_ui()
        self._redraw()
        self._refresh_choices()

    # ---------------------------------------------------------------- UI --
    def _build_ui(self):
        top = ttk.Frame(self.root, padding=6)
        top.pack(side=tk.TOP, fill=tk.X)

        # grid size
        ttk.Label(top, text="Rows:").grid(row=0, column=0, sticky="e")
        self.row_var = tk.StringVar(value=str(self.row))
        ttk.Spinbox(top, from_=1, to=40, width=4,
                    textvariable=self.row_var).grid(row=0, column=1, padx=2)
        ttk.Label(top, text="Columns:").grid(row=0, column=2, sticky="e")
        self.column_var = tk.StringVar(value=str(self.column))
        ttk.Spinbox(top, from_=1, to=40, width=4,
                    textvariable=self.column_var).grid(row=0, column=3, padx=2)
        ttk.Button(top, text="Resize", command=self._resize).grid(
            row=0, column=4, padx=6)
        ttk.Button(top, text="Clear all", command=self._clear_all).grid(
            row=0, column=5, padx=2)

        # edit mode
        mode_box = ttk.LabelFrame(self.root, text="Click action", padding=4)
        mode_box.pack(side=tk.TOP, fill=tk.X, padx=6)
        self.mode = tk.StringVar(value="number")
        self.mode.trace_add("write", lambda *a: self._finish_entry())
        for text, val in MODES:
            ttk.Radiobutton(mode_box, text=text, value=val,
                            variable=self.mode).pack(side=tk.LEFT, padx=4)

        # canvas
        self.canvas = tk.Canvas(self.root, bg=COLOR_BG, highlightthickness=0)
        self.canvas.pack(side=tk.TOP, padx=6, pady=6)
        self.canvas.bind("<Button-1>", self._on_click)
        # right click (and middle click on macOS) erases a cell
        for seq in ("<Button-2>", "<Button-3>"):
            self.canvas.bind(seq, self._on_erase_click)

        # selections (toggle lists)
        sel = ttk.LabelFrame(self.root, text="Search settings", padding=6)
        sel.pack(side=tk.TOP, fill=tk.X, padx=6)

        ttk.Label(sel, text="Algorithm:").grid(row=0, column=0, sticky="e")
        self.algo_var = tk.StringVar(value=ALGORITHMS[0])
        ttk.Combobox(sel, textvariable=self.algo_var, values=ALGORITHMS,
                     state="readonly", width=9).grid(row=0, column=1, padx=4)

        ttk.Label(sel, text="Robot:").grid(row=0, column=2, sticky="e")
        self.robot_var = tk.StringVar()
        self.robot_box = ttk.Combobox(sel, textvariable=self.robot_var,
                                      state="readonly", width=9)
        self.robot_box.grid(row=0, column=3, padx=4)

        ttk.Label(sel, text="Goal:").grid(row=0, column=4, sticky="e")
        self.goal_var = tk.StringVar()
        self.goal_box = ttk.Combobox(sel, textvariable=self.goal_var,
                                     state="readonly", width=9)
        self.goal_box.grid(row=0, column=5, padx=4)

        # submit + status
        bottom = ttk.Frame(self.root, padding=6)
        bottom.pack(side=tk.TOP, fill=tk.X)
        ttk.Button(bottom, text="Submit", command=self._submit).pack(
            side=tk.LEFT)
        self.status = tk.StringVar(value="Map not submitted yet.")
        ttk.Label(bottom, textvariable=self.status, wraplength=480,
                  justify=tk.LEFT).pack(side=tk.LEFT, padx=10)

        # results panel (filled by showResults)
        res = ttk.LabelFrame(self.root, text="Results", padding=6)
        res.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=6, pady=(0, 6))
        self.results_text = tk.Text(res, height=10, width=70, wrap="word",
                                    state=tk.DISABLED, font=("Courier", 10))
        scroll = ttk.Scrollbar(res, command=self.results_text.yview)
        self.results_text.config(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        
    # ----------------------------------------------------------- drawing --
    def _redraw(self):
        c = self.canvas
        c.delete("all")
        # +2: cells start at pixel 1 and end at column*CELL+1, so the last
        # border line needs pixel column*CELL+1 to exist
        c.config(width=self.column * CELL + 2, height=self.row * CELL + 2)

        for row in range(self.row):
            for col in range(self.column):
                x0, y0 = col * CELL + 1, row * CELL + 1   # pixel position
                x1, y1 = x0 + CELL, y0 + CELL
                pos = (row, col)
                fill = COLOR_BG
                if pos in self.blocked:
                    fill = COLOR_BLOCKED
                elif pos in self.robots:
                    fill = COLOR_ROBOT
                elif pos in self.pickups:
                    fill = COLOR_PICKUP
                c.create_rectangle(x0, y0, x1, y1, fill=fill,
                                   outline=COLOR_GRID)

                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                if pos in self.robots:
                    # 'S' with the robot number as a subscript
                    c.create_text(cx - 4, cy - 2, text="S", fill="white",
                                  font=("Helvetica", 18, "bold"))
                    c.create_text(cx + 9, cy + 8,
                                  text=str(self.robots[pos]), fill="white",
                                  font=("Helvetica", 10, "bold"))
                elif pos in self.pickups:
                    c.create_text(cx, cy, text=self.pickups[pos],
                                  fill="white",
                                  font=("Helvetica", 18, "bold"))
                elif pos in self.numbers:
                    # small, in the top-left corner, so a path line drawn
                    # through the cell centre never covers the number
                    c.create_text(x0 + 4, y0 + 3, anchor="nw",
                                text=str(self.numbers[pos]), fill="black",
                                font=("Helvetica", 12, "bold"))

    def _refresh_choices(self):
        """Update the robot / goal toggle lists after the grid changes."""
        robots = [f"Robot {n}" for n in sorted(self.robots.values())]
        goals = sorted(self.pickups.values())

        self.robot_box["values"] = robots
        if self.robot_var.get() not in robots:
            self.robot_var.set(robots[0] if robots else "")

        self.goal_box["values"] = goals
        if self.goal_var.get() not in goals:
            self.goal_var.set(goals[0] if goals else "")

    # ------------------------------------------------------ cell editing --
    def _cell_at(self, event):
        col, row = (event.x - 1) // CELL, (event.y - 1) // CELL
        if 0 <= row < self.row and 0 <= col < self.column:
            return (row, col)
        return None

    def _clear_cell(self, pos):
        self.numbers.pop(pos, None)
        self.robots.pop(pos, None)
        self.pickups.pop(pos, None)
        self.blocked.discard(pos)

    # ---- inline number entry (no dialog box) ----
    def _start_number_entry(self, pos):
        """Puts a text box directly inside the clicked cell."""
        row, col = pos
        var = tk.StringVar(value=str(self.numbers.get(pos, "")))
        e = tk.Entry(self.canvas, textvariable=var, justify="center",
                     font=("Helvetica", 14), bd=0, relief="flat",
                     highlightthickness=2, highlightcolor="orange",
                     highlightbackground="orange")
        self._entry = (e, pos, var)
        self.canvas.create_window(col * CELL + 2, row * CELL + 2, window=e,
                                  anchor="nw", width=CELL - 2,
                                  height=CELL - 2)
        e.focus_set()
        e.select_range(0, "end")
        e.bind("<Return>", lambda ev: self._finish_entry(strict=True))
        e.bind("<KP_Enter>", lambda ev: self._finish_entry(strict=True))
        e.bind("<Escape>", lambda ev: self._finish_entry(commit=False))
        e.bind("<FocusOut>", lambda ev: self._finish_entry())

    def _finish_entry(self, commit=True, strict=False):
        """Closes the inline text box.
        commit : store the typed integer (empty text removes the number).
        strict : on invalid text beep and keep the box open (used for Enter);
                 otherwise invalid text is discarded."""
        if self._entry is None:
            return
        e, pos, var = self._entry
        text = var.get().strip()

        value = None
        if commit and text != "":
            try:
                value = int(text)
            except ValueError:
                if strict:
                    self.root.bell()
                    return
                commit = False

        self._entry = None          # set first: destroy() triggers FocusOut
        e.destroy()
        if not commit:
            return
        if text == "":
            if pos in self.numbers:
                del self.numbers[pos]
                self._after_edit()
        else:
            self._clear_cell(pos)
            self.numbers[pos] = value
            self._after_edit()

    def _on_erase_click(self, event):
        self._finish_entry()
        pos = self._cell_at(event)
        if pos:
            self._clear_cell(pos)
            self._after_edit()

    def _on_click(self, event):
        self._finish_entry()
        pos = self._cell_at(event)
        if pos is None:
            return
        mode = self.mode.get()

        if mode == "number":
            self._start_number_entry(pos)
            return

        elif mode == "robot":
            if pos in self.robots:           # clicking again removes it
                self._clear_cell(pos)
            else:
                self._clear_cell(pos)
                used = set(self.robots.values())
                n = 1
                while n in used:
                    n += 1
                self.robots[pos] = n

        elif mode == "pickup":
            if pos in self.pickups:
                self._clear_cell(pos)
            else:
                used = set(self.pickups.values())
                letter = next((ch for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                               if ch not in used), None)
                if letter is None:
                    messagebox.showinfo("Limit reached",
                                        "At most 26 pickup locations.")
                    return
                self._clear_cell(pos)
                self.pickups[pos] = letter

        elif mode == "blocked":
            if pos in self.blocked:
                self.blocked.discard(pos)
            else:
                self._clear_cell(pos)
                self.blocked.add(pos)

        elif mode == "erase":
            self._clear_cell(pos)

        self._after_edit()

    def _after_edit(self):
        self._redraw()
        self._refresh_choices()
        self.clearResults()
        self.status.set("Map changed - press Submit to confirm.")

    # ---------------------------------------------------- grid-level ops --
    def _resize(self):
        self._finish_entry()
        try:
            row = int(self.row_var.get())
            column = int(self.column_var.get())
            if not (1 <= row <= 40 and 1 <= column <= 40):
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid size",
                                 "Rows and columns must be integers 1-40.")
            return
        self.row, self.column = row, column

        def inside(p):
            return p[0] < row and p[1] < column

        self.numbers = {p: v for p, v in self.numbers.items() if inside(p)}
        self.robots = {p: v for p, v in self.robots.items() if inside(p)}
        self.pickups = {p: v for p, v in self.pickups.items() if inside(p)}
        self.blocked = {p for p in self.blocked if inside(p)}
        self._after_edit()

    def _clear_all(self):
        self._finish_entry()
        self.numbers.clear()
        self.robots.clear()
        self.pickups.clear()
        self.blocked.clear()
        self._after_edit()

    # ------------------------------------------------------------ submit --
    def _submit(self):
        self._finish_entry()
        if not self.robots:
            messagebox.showwarning("Missing robot",
                                   "Place at least one robot start square.")
            return
        if not self.pickups:
            messagebox.showwarning("Missing goal",
                                   "Place at least one pickup location.")
            return

        robot_items = sorted(self.robots.items(), key=lambda kv: kv[1])
        pickup_items = sorted(self.pickups.items(), key=lambda kv: kv[1])

        # Create a Map object for the map inputted by the user
        self.map = Map(
            rows=self.row,      
            columns=self.column,
            blockedCells=sorted(self.blocked),
            robotPositions=[p for p, _ in robot_items],
            pickupLocations=[p for p, _ in pickup_items],
            cellCosts=dict(self.numbers),
        )

        robot_num = int(self.robot_var.get().split()[-1])
        goal_letter = self.goal_var.get()
        self.selection = Selection(
            self.algo_var.get(),   # which algorithm
            robot_num,     # which robot
            goal_letter,    # which goal
            self.map.robotPositions[
                [n for _, n in robot_items].index(robot_num)],  # robot position
            self.map.pickupLocations[
                [l for _, l in pickup_items].index(goal_letter)]    # goal position
        )

        self.status.set(
            f"Map stored: {self.row} rows x {self.column} columns, "
            f"{len(self.map.robotPositions)} robot(s), "
            f"{len(self.map.pickupLocations)} goal(s), "
            f"{len(self.map.blockedCells)} blocked.  "
            f"Selected: {self.selection.algorithm}, "
            f"Robot {robot_num}, Goal {goal_letter}.")
        print("--- Map")
        print("Size:", self.map.size())
        print("Robots:", self.map.getRobotPositions())
        print("Goals:", self.map.getGoals())
        print("Blocked:", self.map.getBlockedCells())
        print("Costs: ", self.map.costs)
        print("--- Selection:", self.selection)
    
        self.clearResults()
        if self.on_submit1 is not None:
            self.on_submit1(self.map, self.selection)


        # -- path drawing ------------------------------------------------------
    DIRECTIONS = {"UP": (-1, 0), "DOWN": (1, 0),
                  "LEFT": (0, -1), "RIGHT": (0, 1)}

    def _cells_from_actions(self, start, actions):
        """Converts a start cell (row, col) and a list of action strings
        (UP / DOWN / LEFT / RIGHT) into the list of visited cells."""
        row, col = start
        cells = [(row, col)]
        for a in actions:
            key = str(a).strip().upper()
            if key not in self.DIRECTIONS:
                raise ValueError(f"Unknown action: {a!r}")
            dr, dc = self.DIRECTIONS[key]
            row, col = row + dr, col + dc
            if not (0 <= row < self.row and 0 <= col < self.column):
                raise ValueError(f"Action {a!r} leaves the map at {(row, col)}")
            cells.append((row, col))
        return cells

    def showPath(self, start, actions, color="red", clear=True):
        """Draws a line on the map following `actions` from `start`.
        start   : (row, col) cell where the path begins (e.g. the robot).
        actions : list of strings such as ["RIGHT", "DOWN", "DOWN", "LEFT"].
        color   : line color (use different colors to compare algorithms).
        clear   : remove previously drawn paths first (False = overlay).
        Returns the list of visited cells."""
        if clear:
            self.clearPath()
        cells = self._cells_from_actions(start, actions)
        if len(cells) < 2:
            return cells

        coords = []
        for row, col in cells:                       # cell centres in pixels
            coords += [col * CELL + 1 + CELL / 2, row * CELL + 1 + CELL / 2]
        self.canvas.create_line(*coords, fill=color, width=4, arrow=tk.LAST,
                                arrowshape=(12, 14, 6), capstyle=tk.ROUND,
                                joinstyle=tk.ROUND, tags="path")
        self.root.update_idletasks()
        return cells

    def clearPath(self):
        """Removes all drawn paths (editing the map also clears them)."""
        self.canvas.delete("path")

    # -- results display -----------------------------------------------------
    COLOR_PATH = "red"

    def showResults(self, result, draw_path=True):
        """Shows the outcome of a search in the Results panel and
        (optionally) draws the solution path on the map.

        result : an object with these attributes
                   algorithm : str               name of the algorithm
                   cost      : int | None        total cost
                   solution  : list[(row, col)]  cells from start to goal
                               ((row, col) tuples or State objects)
                   moves     : list[str]         "UP"/"DOWN"/"LEFT"/"RIGHT"
                   expanded  : list[(row, col)]  cells in expansion order
                   time_ms   : float             running time in milliseconds
        An empty/None solution is reported as "No solution found"."""
        solution = result.solution
        expanded = result.expanded
        moves = list(result.moves or [])
        found = bool(solution)

        self.clearPath()
        t = self.results_text
        t.config(state=tk.NORMAL)
        t.delete("1.0", tk.END)
        t.tag_configure("title", font=("Courier", 10, "bold"))

        t.insert(tk.END, f"Algorithm: {result.algorithm}\n", "title")
        t.insert(tk.END, "One-way cost: "
                         + (str(result.cost) if found else "-") + " minutes\n")
        t.insert(tk.END, "Roundtrip cost: "
                 + (str(result.cost * 2) if found else "-") + " minutes\n")
        t.insert(tk.END, f"Runtime: {result.time_ms:.3f} ms\n")
        if found:
            t.insert(tk.END, f"Moves ({len(moves)}): "
                     + ", ".join(str(m) for m in moves) + "\n")
            t.insert(tk.END, f"Solution ({len(solution)} cells): "
                     + " -> ".join(str(c) for c in solution) + "\n")
        else:
            t.insert(tk.END, "No solution found\n")
        t.insert(tk.END, f"Expanded ({len(expanded)} cells): "
                 + ", ".join(str(c) for c in expanded) + "\n")
        t.config(state=tk.DISABLED)

        if draw_path and found and len(solution) > 1:
            self.showPath(solution[0], moves, color=self.COLOR_PATH)

    def clearResults(self):
        """Empties the Results panel and removes any drawn path."""
        t = self.results_text
        t.config(state=tk.NORMAL)
        t.delete("1.0", tk.END)
        t.config(state=tk.DISABLED)
        self.clearPath()
        
    # --- public accessors --------------------------------------------------
    def getMap(self):
        """Returns the Map object created when the user clicked Submit,
        or None if Submit has not been clicked successfully yet."""
        return self.map

    def getSelection(self):
        """Returns a dict with the algorithm, robot and goal chosen at the
        time of the last Submit (None if not submitted yet)."""
        return self.selection

    def run(self):
        """Shows the window and blocks until it is closed.
        Returns the submitted Map object (or None)."""
        self.root.mainloop()
        return self.getMap()


if __name__ == "__main__":
    gridMap = UserInterface()
    gridMap.run()                    # blocks until the window is closed