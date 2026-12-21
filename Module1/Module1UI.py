"""
Interactive grid map for robot path-planning experiments.

Coordinates are (row, column): row    = 0 .. Module1UI.row-1    (top to bottom),
                               column = 0 .. Module1UI.column-1 (left to right).
The origin (0, 0) is the top-left cell.

Run:  python grid_map.py
Requires only the Python standard library (tkinter).
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])) 

import math
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import map_presets.map_io as map_io
from include1.Map import Map
from include1.Selection import Selection
from include1.Result import Result


# --------------------------------------------------------------------------
# Interactive GUI
# --------------------------------------------------------------------------
SUBSCRIPTS = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")

CELL = 50                      # largest pixel size of one square (small maps)
MIN_CELL = 18                  # smallest pixel size (keeps 50x50 readable)
FIT_PIXELS = 600               # cells shrink so a map is about this many px wide
MAX_ROWS = 50
MAX_COLUMNS = 50
HDR_W = 32                     # width of the row-number strip (px)
HDR_H = 22                     # height of the column-number strip (px)
COLOR_HDR_BG = "#e6e6e6"
COLOR_HDR_FG = "#333333"
COLOR_HOVER = "#ffd8a8"        # light orange: cell / index under the mouse
COLOR_HOVER_BORDER = "#ff9f1c"
VIEW_MAX_W = 760               # visible map area; bigger maps scroll
VIEW_MAX_H = 340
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


class Module1UI:
    DEFAULT_TITLE_1 = "Module 1: Robot Path Planning"

    def __init__(self, title=DEFAULT_TITLE_1,
                 row=DEFAULT_ROWS, column=DEFAULT_COLUMNS, on_submit1=None):   # number of rows / columns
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

        self.cell = self._compute_cell()   # current square size in pixels
        self._full_size = (0, 0)           # map size in pixels
        self._region = None                # current canvas scroll region
        self._cell_rects = {}              # (row, col) -> (rect id, fill)
        self._hover = None                 # (row, col) under the mouse

        self.root = tk.Tk()
        self.root.title(title)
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
        ttk.Spinbox(top, from_=1, to=MAX_ROWS, width=4,
                    textvariable=self.row_var).grid(row=0, column=1, padx=2)
        ttk.Label(top, text="Columns:").grid(row=0, column=2, sticky="e")
        self.column_var = tk.StringVar(value=str(self.column))
        ttk.Spinbox(top, from_=1, to=MAX_COLUMNS, width=4,
                    textvariable=self.column_var).grid(row=0, column=3, padx=2)
        ttk.Button(top, text="Resize", command=self._resize).grid(
            row=0, column=4, padx=6)
        ttk.Button(top, text="Clear all", command=self._clear_all).grid(
            row=0, column=5, padx=2)

        # preset maps (row 1 of the top bar)
        ttk.Label(top, text="Preset:").grid(row=1, column=0, sticky="e", pady=(4, 0))
        self.preset_size_var = tk.StringVar(value=str(map_io.SIZES[0]))
        ttk.Combobox(top, textvariable=self.preset_size_var, state="readonly", width=4,
                     values=[str(n) for n in map_io.SIZES]).grid(row=1, column=1, padx=2, pady=(4, 0))
        ttk.Label(top, text="Test case:").grid(row=1, column=2, sticky="e", pady=(4, 0))
        self.preset_case_var = tk.StringVar(value="1")
        ttk.Combobox(top, textvariable=self.preset_case_var, state="readonly", width=4,
                     values=[str(i) for i in range(1, map_io.PRESETS_PER_SIZE + 1)]
                     ).grid(row=1, column=3, padx=2, pady=(4, 0))
        ttk.Button(top, text="Load preset", command=self._load_preset).grid(
            row=1, column=4, padx=6, pady=(4, 0))
        ttk.Button(top, text="Open…", command=self._open_map_file).grid(
            row=1, column=5, padx=2, pady=(4, 0))
        ttk.Button(top, text="Save…", command=self._save_map_file).grid(
            row=1, column=6, padx=2, pady=(4, 0))
        
        # edit mode
        mode_box = ttk.LabelFrame(self.root, text="Customize the map", padding=4)
        mode_box.pack(side=tk.TOP, fill=tk.X, padx=6)
        self.mode = tk.StringVar(value="number")
        self.mode.trace_add("write", lambda *a: self._finish_entry())
        for text, val in MODES:
            ttk.Radiobutton(mode_box, text=text, value=val,
                            variable=self.mode).pack(side=tk.LEFT, padx=4)

        # canvas
        # canvas inside a frame with scrollbars, so big maps can be panned
        canvas_frame = ttk.Frame(self.root)
        canvas_frame.rowconfigure(0, weight=1)
        canvas_frame.columnconfigure(0, weight=1)

        # layout:   corner | column numbers
        #           row nums | map canvas | vertical scrollbar
        #                    | horizontal scrollbar
        canvas_frame.rowconfigure(1, weight=1)
        canvas_frame.columnconfigure(1, weight=1)
        canvas_frame.rowconfigure(0, weight=0)
        canvas_frame.columnconfigure(0, weight=0)

        self.canvas = tk.Canvas(canvas_frame, bg=COLOR_BG,
                                highlightthickness=0)
        self.col_header = tk.Canvas(canvas_frame, bg=COLOR_HDR_BG, width=1,
                                    height=HDR_H, highlightthickness=0)
        self.row_header = tk.Canvas(canvas_frame, bg=COLOR_HDR_BG,
                                    width=HDR_W, height=1,
                                    highlightthickness=0)
        corner = tk.Frame(canvas_frame, bg=COLOR_HDR_BG, width=HDR_W,
                          height=HDR_H)
        self.vbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL,
                                  command=self.canvas.yview)
        self.hbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL,
                                  command=self.canvas.xview)
        # the index strips follow the map whenever it scrolls
        self.canvas.configure(xscrollcommand=self._on_xscroll,
                              yscrollcommand=self._on_yscroll)
        corner.grid(row=0, column=0)
        self.col_header.grid(row=0, column=1, sticky="ew")
        self.row_header.grid(row=1, column=0, sticky="ns")
        self.canvas.grid(row=1, column=1, sticky="nsew")
        self.vbar.grid(row=1, column=2, sticky="ns")
        self.hbar.grid(row=2, column=1, sticky="ew")

        self.canvas.bind("<Configure>", self._update_scrollregion)  # re-centre
        self.canvas.bind("<Motion>", self._on_motion)               # highlight
        self.canvas.bind("<Leave>", lambda e: self._set_hover(None))
        self.canvas.bind("<Button-1>", self._on_click)
        # right click (and middle click on macOS) erases a cell
        for seq in ("<Button-2>", "<Button-3>"):
            self.canvas.bind(seq, self._on_erase_click)

        # mouse-wheel scrolling: wheel = vertical, Shift+wheel = horizontal
        for w in (self.canvas, self.col_header, self.row_header):
            w.bind("<MouseWheel>", self._on_mousewheel)              # Win/macOS
            w.bind("<Button-4>", self._on_mousewheel)                # Linux up
            w.bind("<Button-5>", self._on_mousewheel)                # Linux down

        # selections (toggle lists)
        sel = ttk.LabelFrame(self.root, text="Search settings", padding=6)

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

        # NEW: show the details of how the search works?
        self.details_var = tk.BooleanVar(value=False)
        details_box = ttk.LabelFrame(sel, text="Show search details", padding=(6, 0))
        details_box.grid(row=0, column=6, padx=(10, 2))
        ttk.Radiobutton(details_box, text="Yes", value=True,
                        variable=self.details_var).pack(side=tk.LEFT, padx=2)
        ttk.Radiobutton(details_box, text="No", value=False,
                        variable=self.details_var).pack(side=tk.LEFT, padx=2)

        # Submit sits on the same line as the search settings
        ttk.Button(sel, text="Submit", command=self._submit).grid(
            row=0, column=7, padx=(14, 2))          # was column=6

        # submit + status
        bottom = ttk.Frame(self.root, padding=6)
        self.status = tk.StringVar(value="Map not submitted yet.")
        ttk.Label(bottom, textvariable=self.status, wraplength=480,
                  justify=tk.LEFT).pack(side=tk.LEFT, padx=4)

        # results panel (filled by showResults)
        res = ttk.LabelFrame(self.root, text="Results", padding=6)
        self.results_text = tk.Text(res, height=8, width=70, wrap="word",
                                    state=tk.DISABLED, font=("Courier", 10))
        scroll = ttk.Scrollbar(res, command=self.results_text.yview)
        self.results_text.config(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Packing order matters: Tk gives space to widgets in the order they
        # are packed, and clips the LAST ones when the window is too small.
        # So the Results panel, Submit row and settings are packed first
        # (from the bottom up) and the map takes whatever space is left;
        # a big map can then never push the Results panel off the window.
        res.pack(side=tk.BOTTOM, fill=tk.BOTH, padx=6, pady=(0, 6))
        bottom.pack(side=tk.BOTTOM, fill=tk.X)
        sel.pack(side=tk.BOTTOM, fill=tk.X, padx=6)
        canvas_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True,
                          padx=6, pady=6)

        
    # ----------------------------------------------------------- drawing --
    def _compute_cell(self):
        """Square size in pixels: big for small maps, smaller as the map
        grows (never below MIN_CELL, never above CELL)."""
        biggest = max(self.row, self.column)
        return max(MIN_CELL, min(CELL, FIT_PIXELS // biggest))

    def _font(self, base_size, minimum, weight="bold"):
        """Helvetica font whose size follows the current cell size."""
        size = max(minimum, int(base_size * self.cell / CELL))
        return ("Helvetica", size, weight)

    def _on_xscroll(self, first, last):
        self.hbar.set(first, last)
        self.col_header.xview_moveto(first)
        self._refresh_hover_from_pointer()

    def _on_yscroll(self, first, last):
        self.vbar.set(first, last)
        self.row_header.yview_moveto(first)
        self._refresh_hover_from_pointer()

    def _draw_headers(self):
        """Row / column index strips. They live in their own canvases, so
        they stay visible while the map is scrolled."""
        cell = self.cell
        font = self._font(10, 7, "normal")
        self.col_header.delete("all")
        self.row_header.delete("all")
        self.col_header.config(xscrollincrement=cell)
        self.row_header.config(yscrollincrement=cell)
        for col in range(self.column):
            self.col_header.create_text(col * cell + 1 + cell / 2, HDR_H / 2,
                                        text=str(col), font=font,
                                        fill=COLOR_HDR_FG)
        for row in range(self.row):
            self.row_header.create_text(HDR_W / 2, row * cell + 1 + cell / 2,
                                        text=str(row), font=font,
                                        fill=COLOR_HDR_FG)

    def _update_scrollregion(self, event=None):
        """Centres the map: when the map is smaller than the visible area,
        the scroll region is padded equally on both sides, so the map sits
        in the middle. When it is bigger, the region is exactly the map."""
        full_w, full_h = self._full_size
        view_w = event.width if event else self.canvas.winfo_width()
        view_h = event.height if event else self.canvas.winfo_height()
        pad_x = max(0, (view_w - full_w) // 2)
        pad_y = max(0, (view_h - full_h) // 2)
        region = (-pad_x, -pad_y, full_w + pad_x, full_h + pad_y)
        if region != self._region:
            self._region = region
            self.canvas.config(scrollregion=region)
            # the strips share the map's range along their long side
            self.col_header.config(scrollregion=(region[0], 0, region[2],
                                                 HDR_H))
            self.row_header.config(scrollregion=(0, region[1], HDR_W,
                                                 region[3]))
            if pad_x:
                self.canvas.xview_moveto(0)
            if pad_y:
                self.canvas.yview_moveto(0)

    def _on_mousewheel(self, event):
        # Linux sends Button-4/5; Windows/macOS send <MouseWheel> with delta
        step = -1 if (event.num == 4 or getattr(event, "delta", 0) > 0) else 1
        if event.state & 0x1:                      # Shift held -> sideways
            self.canvas.xview_scroll(step, "units")
        else:
            self.canvas.yview_scroll(step, "units")

    def _redraw(self):
        c = self.canvas
        c.delete("all")
        self._cell_rects = {}
        self._hover = None
        cell = self.cell = self._compute_cell()
        s = cell / CELL                              # scale factor for details

        # +2: cells start at pixel 1 and end at column*cell+1, so the last
        # border line needs pixel column*cell+1 to exist
        full_w, full_h = self.column * cell + 2, self.row * cell + 2
        # visible area is capped; anything bigger is reached with the scrollbars
        self._full_size = (full_w, full_h)
        c.config(width=min(full_w, VIEW_MAX_W), height=min(full_h, VIEW_MAX_H),
                 xscrollincrement=cell, yscrollincrement=cell)
        self._draw_headers()
        self._update_scrollregion()

        for row in range(self.row):
            for col in range(self.column):
                x0, y0 = col * cell + 1, row * cell + 1   # pixel position
                x1, y1 = x0 + cell, y0 + cell
                pos = (row, col)
                fill = COLOR_BG
                if pos in self.blocked:
                    fill = COLOR_BLOCKED
                elif pos in self.robots:
                    fill = COLOR_ROBOT
                elif pos in self.pickups:
                    fill = COLOR_PICKUP
                rect = c.create_rectangle(x0, y0, x1, y1, fill=fill,
                                          outline=COLOR_GRID)
                self._cell_rects[pos] = (rect, fill)

                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                if pos in self.robots:
                    # 'S' with the robot number as a subscript
                    c.create_text(cx - 4 * s, cy - 2 * s, text="S",
                                  fill="white", font=self._font(18, 8))
                    c.create_text(cx + 9 * s, cy + 8 * s,
                                  text=str(self.robots[pos]), fill="white",
                                  font=self._font(10, 6))
                elif pos in self.pickups:
                    c.create_text(cx, cy, text=self.pickups[pos],
                                  fill="white", font=self._font(18, 8))
                elif pos in self.numbers:
                    # small, in the top-left corner, so a path line drawn
                    # through the cell centre never covers the number
                    c.create_text(x0 + 4 * s, y0 + 3 * s, anchor="nw",
                                  text=str(self.numbers[pos]), fill="black",
                                  font=self._font(12, 6))

        self._refresh_hover_from_pointer()      # keep highlight after edits

    # --------------------------------------------------------- hover ------
    def _on_motion(self, event):
        pos = self._cell_at(event)
        if pos != self._hover:
            self._set_hover(pos)

    def _refresh_hover_from_pointer(self):
        """Highlights the cell currently under the mouse pointer (also used
        after scrolling or redrawing, when the mouse itself did not move)."""
        c = self.canvas
        x = c.winfo_pointerx() - c.winfo_rootx()
        y = c.winfo_pointery() - c.winfo_rooty()
        pos = None
        if 0 <= x < c.winfo_width() and 0 <= y < c.winfo_height():
            pos = self._cell_at_xy(x, y)
        if pos != self._hover:
            self._set_hover(pos)

    def _set_hover(self, pos):
        """Light-orange highlight on the cell under the mouse and on its row
        and column numbers. pos = (row, col) or None to remove it."""
        c = self.canvas
        for w in (c, self.col_header, self.row_header):
            w.delete("hover")
        if self._hover in self._cell_rects:          # restore the old fill
            rect, fill = self._cell_rects[self._hover]
            c.itemconfig(rect, fill=fill)
        if pos not in self._cell_rects:
            self._hover = None
            return
        self._hover = pos

        row, col = pos
        cell = self.cell
        x0, y0 = col * cell + 1, row * cell + 1
        rect, fill = self._cell_rects[pos]
        if fill == COLOR_BG:        # empty / numbered cell: tint it; blocked,
            c.itemconfig(rect, fill=COLOR_HOVER)   # robot, pickup keep colour
        c.create_rectangle(x0, y0, x0 + cell, y0 + cell, fill="",
                           outline=COLOR_HOVER_BORDER, width=2, tags="hover")
        c.tag_raise("path")

        self.col_header.create_rectangle(
            x0, 0, x0 + cell, HDR_H, fill=COLOR_HOVER,
            outline=COLOR_HOVER_BORDER, tags="hover")
        self.row_header.create_rectangle(
            0, y0, HDR_W, y0 + cell, fill=COLOR_HOVER,
            outline=COLOR_HOVER_BORDER, tags="hover")
        self.col_header.tag_lower("hover")           # keep the numbers visible
        self.row_header.tag_lower("hover")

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
        return self._cell_at_xy(event.x, event.y)

    def _cell_at_xy(self, wx, wy):
        # canvasx/canvasy convert window pixels to canvas pixels (scrolling)
        x, y = self.canvas.canvasx(wx), self.canvas.canvasy(wy)
        col, row = int((x - 1) // self.cell), int((y - 1) // self.cell)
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
                     font=self._font(14, 9, "normal"), bd=0, relief="flat",
                     highlightthickness=2, highlightcolor="orange",
                     highlightbackground="orange")
        self._entry = (e, pos, var)
        # on tiny cells the box is a bit larger than the cell so it stays usable
        self.canvas.create_window(col * self.cell + 2, row * self.cell + 2,
                                  window=e, anchor="nw",
                                  width=max(self.cell - 2, 36),
                                  height=max(self.cell - 2, 24))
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
    def _apply_map(self, m, label):
        """Replaces the grid by the content of a Map. The user can keep editing."""
        self._finish_entry()
        self.row, self.column = m.rows, m.columns
        self.row_var.set(str(m.rows))
        self.column_var.set(str(m.columns))
        self.blocked = set(m.blockedCells)
        self.robots = {pos: n for n, pos in m.robotPositions.items()}
        self.pickups = {pos: l for l, pos in m.pickupPositions.items()}
        self.numbers = {p: v for p, v in m.costs.items() if v != 1}   # chỉ ô có cost khác 1
        self._after_edit()
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)
        self.status.set(f"Loaded {label}. You can still edit it; press Submit to confirm.")

    def _load_preset(self):
        n, i = int(self.preset_size_var.get()), int(self.preset_case_var.get())
        try:
            m = map_io.load_preset(n, i)
        except FileNotFoundError:
            messagebox.showerror("Preset not found",
                                 "Run  python map_io.py  once to create the preset maps.")
            return
        self._apply_map(m, f"preset {n}x{n} #{i}")

    def _open_map_file(self):
        path = filedialog.askopenfilename(initialdir=map_io.MAP_DIR,
                                          filetypes=[("Map JSON", "*.json")])
        if path:
            try:
                self._apply_map(map_io.load_map(path), path)
            except (ValueError, KeyError) as e:
                messagebox.showerror("Invalid map file", str(e))

    def _save_map_file(self):
        """Saves the current grid (preset + edits, or hand-made) as a reusable test."""
        self._finish_entry()
        m = self._make_map()
        if not map_io.validate(m) and not messagebox.askyesno(
                "Warning", "A robot cannot reach some pickup. Save anyway?"):
            return
        path = filedialog.asksaveasfilename(initialdir=map_io.MAP_DIR, defaultextension=".json",
                                            filetypes=[("Map JSON", "*.json")])
        if path:
            map_io.save_map(path, m)
            self.status.set(f"Saved map to {path}")

    def _resize(self):
        self._finish_entry()
        try:
            row = int(self.row_var.get())
            column = int(self.column_var.get())
            if not (1 <= row <= MAX_ROWS and 1 <= column <= MAX_COLUMNS):
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid size",
                                 f"Rows must be integers 1-{MAX_ROWS} and columns 1-{MAX_COLUMNS}.")
            return
        self.row, self.column = row, column

        def inside(p):
            return p[0] < row and p[1] < column

        self.numbers = {p: v for p, v in self.numbers.items() if inside(p)}
        self.robots = {p: v for p, v in self.robots.items() if inside(p)}
        self.pickups = {p: v for p, v in self.pickups.items() if inside(p)}
        self.blocked = {p for p in self.blocked if inside(p)}
        self._after_edit()
        self.canvas.xview_moveto(0)     # new size -> start from the top-left
        self.canvas.yview_moveto(0)

    def _clear_all(self):
        self._finish_entry()
        self.numbers.clear()
        self.robots.clear()
        self.pickups.clear()
        self.blocked.clear()
        self._after_edit()


    def _make_map(self):
        """Builds a Map from the grid as it is right now (does not store it)."""
        robot_positions = {n: pos for pos, n in sorted(self.robots.items(), key=lambda kv: kv[1])}
        pickup_positions = {l: pos for pos, l in sorted(self.pickups.items(), key=lambda kv: kv[1])}
        return Map(
            rows=self.row,
            columns=self.column,
            blockedCells=sorted(self.blocked),
            robotPositions=robot_positions,
            pickupPositions=pickup_positions,
            cellCosts=dict(self.numbers),
        )
    
    def _build_map(self):
        """Builds a Map object from the grid as it is right now and stores
        it in self.map. Used by Submit and (in UI2) by Schedule."""
        # UI stores (row, col) -> number / letter; the Map wants the reverse:
        # robotNumber -> (row, col) and pickupTask -> (row, col)
        self.map = self._make_map()
        return self.map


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

        # Create a Map object for the map inputted by the user
        self._build_map()

        robot_num = int(self.robot_var.get().split()[-1])
        goal_letter = self.goal_var.get()
        self.selection = Selection(
            self.algo_var.get(),    # which algorithm
            robot_num,     # which robot
            goal_letter,   # which goal
            self.details_var.get()  # show details of the search on terminal?
        )

        self.status.set(
            #f"Map stored: {self.row} rows x {self.column} columns, "
            #f"{len(self.map.robotPositions)} robot(s), "
            #f"{len(self.map.pickupLocations)} goal(s), "
            #f"{len(self.map.blockedCells)} blocked.  "
            f"Selected: {self.selection.algorithm}, "
            f"Robot {robot_num}, Goal {goal_letter}.")
        # print("--- Map")
        # print("Size:", self.map.size())
        # print("Robots:", self.map.robotPositions)
        # print("Goals:", self.map.pickupPositions)
        # print("Blocked:", self.map.blockedCells)
        # print("Costs: ", self.map.costs)
        # print("--- Selection:", self.selection)
    
        self.clearResults()
        if self.on_submit1 is not None:
            result : Result = self.on_submit1(self.map, self.selection)
            if result is None:
                messagebox.showinfo(
                "Not available",
                f"{self.selection.algorithm} has not been implemented yet.")
            else: self.showResults(result)
            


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

        cell = self.cell
        s = cell / CELL
        coords = []
        for row, col in cells:                       # cell centres in pixels
            coords += [col * cell + 1 + cell / 2, row * cell + 1 + cell / 2]
        self.canvas.create_line(*coords, fill=color,
                                width=max(2, round(4 * s)), arrow=tk.LAST,
                                arrowshape=(max(6, 12 * s), max(7, 14 * s),
                                            max(3, 6 * s)),
                                capstyle=tk.ROUND, joinstyle=tk.ROUND,
                                tags="path")
        self.root.update_idletasks()
        return cells

    def clearPath(self):
        """Removes all drawn paths (editing the map also clears them)."""
        self.canvas.delete("path")

    # -- results display -----------------------------------------------------
    COLOR_PATH = "red"

    def showResults(self, result : Result, draw_path=True):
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
        solution = result.solution if result is not None else []
        expanded = result.expanded if result is not None else []
        moves = list(result.moves if result is not None else [])
        found = bool(solution)

        self.clearPath()
        t = self.results_text
        t.config(state=tk.NORMAL)
        t.delete("1.0", tk.END)
        t.tag_configure("title", font=("Courier", 10, "bold"))

        t.insert(tk.END, f"Algorithm: {result.algorithm}\n", "title")
        t.insert(tk.END, "One-way cost: "
                         + (str(result.onewayCost) if found else "-") + " minutes\n")
        t.insert(tk.END, "Roundtrip cost: "
                 + (str(result.onewayCost * 2) if found else "-") + " minutes\n")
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
    gridMap = Module1UI()
    gridMap.run()                    # blocks until the window is closed