"""
Scheduling UI for Module 2.

Two-sided window:

  LEFT  - exactly the Module 1 map UI (it re-uses UI.py's map code unchanged:
          scrolling, cell highlight, row / column index strips, inline cost
          entry, mouse wheel, ...) plus the Search settings and the Submit
          button.  Submit builds a Map object and a Selection object, exactly
          like UI.py does.

  RIGHT - scheduling inputs:
          * "Time slots": Slot 1, Slot 2, ... each with a duration (minutes)
          * "Task specific constraints": one row per pickup location (A, B, ..)
            where the user types the robots and the time slots the task may use
          * "Precedence constraints": type e.g.  A < B <= C, D = E
            (<  strictly earlier slot, <=  same or earlier slot, =  same slot);
            checked as you type
          * a "Schedule" button

Clicking Schedule builds three plain dictionaries and shows them in the
Confirmation panel / hands them to the caller:

    slots                  {slot_number: duration}
                           e.g. {1: 60, 2: 45, 3: 60}

    unary_constraints      {"slot_specific":  {task name: [slot numbers]},
                            "robot_specific": {task name: [robot numbers]}}
                           e.g. {"slot_specific":  {"A": [1, 2], "B": [1, 2, 3]},
                                 "robot_specific": {"A": [1],    "B": [1, 2]}}

    precedence_constraints {"before":         [(T1, T2)],   T1 <  T2
                            "same":           [(T1, T2)],   T1 =  T2
                            "before_or_same": [(T1, T2)]}   T1 <= T2
                           e.g. {"before": [("A", "B")], "same": [],
                                 "before_or_same": [("B", "C")]}

Run through Module2.py  (or directly:  python UI2.py)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pprint
import re
import tkinter as tk
from tkinter import ttk, messagebox
import map_presets.map_io as map_io

from Module1.Module1UI import (Module1UI, DEFAULT_ROWS, DEFAULT_COLUMNS, MODES,
                ALGORITHMS, MAX_ROWS, MAX_COLUMNS, COLOR_BG, COLOR_HDR_BG,
                HDR_W, HDR_H)

SLOT_SPECIFIC = "slot_specific"
ROBOT_SPECIFIC = "robot_specific"
BEFORE = "before"
SAME = "same"
BEFORE_OR_SAME = "before_or_same"
DIFFERENT = "different"
SCHEDULING_ALGORITHMS = ("Backtracking",
                         "Backtracking + MRV",
                         "Backtracking + MRV + FC")
DEFAULT_SLOT_COUNT = 3
DEFAULT_SLOT_MINUTES = "60"
VIEW_W, VIEW_H = 520, 340  # visible map area in pixels; bigger maps scroll
SCROLL_H = 130             # fixed height (pixels) of the Time slots / Task
                           # list areas; longer lists scroll inside it

_OP_RE = re.compile(r"(<=|=<|==|=|<|!=)")      # longest operators first
_STATEMENT_SEP = re.compile(r"[,;\n]+")
_OP_ALIASES = {"=<": "<=", "==": "="}

COLOR_OK, COLOR_BAD, COLOR_MUTED = "#1b7f6b", "#b00020", "#666666"
COLOR_TASK_BG, COLOR_TASK_BORDER = "#d6efe9", "#8fcfc0"
COLOR_IDLE_BG, COLOR_IDLE_BORDER = "#eef0f4", "#d0d4dc"

def parse_precedence(text, task_names):
    """Parses precedence constraints typed as free text.

    Slots are numbered in time order, so for tasks A and B:
        A < B     slot(A) <  slot(B)   (A strictly before B)
        A <= B    slot(A) <= slot(B)   (A before B, or in the same slot)
        A = B     slot(A) == slot(B)   (same slot)
        A != B    slot(A) != slot(B)   (different slot)

    Statements are separated by commas, semicolons or new lines, and may be
    chained:  "A < B <= C, D = E"  ->  (A<B), (B<=C), (D=E).
    Returns a list of (left, op, right) tuples, op in {"<", "<=", "=", "!="}.
    Raises ValueError with a readable message on bad input.
    """
    names = {n.upper(): n for n in task_names}
    shown = ", ".join(sorted(names.values())) or "none"
    result = []
    for stmt in (s.strip() for s in _STATEMENT_SEP.split(text)):
        if not stmt:
            continue
        parts = [p.strip() for p in _OP_RE.split(stmt)]
        operands, ops = parts[0::2], parts[1::2]
        if not ops:
            raise ValueError(f"'{stmt}': missing operator. Use <, <=, = or !=  "
                             f"(e.g. A < B).")
        for operand in operands:
            if not operand:
                raise ValueError(f"'{stmt}': a task name is missing next to "
                                 f"an operator.")
            if operand.upper() not in names:
                raise ValueError(f"'{stmt}': there is no task '{operand}' "
                                 f"(tasks: {shown}).")
        for left, op, right in zip(operands, ops, operands[1:]):
            op = _OP_ALIASES.get(op, op)
            a, b = names[left.upper()], names[right.upper()]
            if a == b:
                if op == "<":
                    raise ValueError(f"'{a} < {a}' can never hold.")
                continue                    # A <= A, A = A: always true
            if (a, op, b) not in result:
                result.append((a, op, b))
    _check_consistent(result)
    return result


def _check_consistent(constraints):
    """Raises ValueError if the constraints cannot all hold at once, i.e. if
    some task would have to be strictly before itself (A < B and B <= A...)."""
    reach = {}                              # reach[x] = tasks that x must be <= to
    for a, op, b in constraints:
        reach.setdefault(a, set()).add(b)
        reach.setdefault(b, set())
        if op == "=":
            reach[b].add(a)
    for k in reach:                         # transitive closure (Warshall)
        for i in reach:
            if k in reach[i]:
                reach[i] |= reach[k]
    for a, op, b in constraints:
        if op == "<" and a in reach[b]:
            raise ValueError(f"Constraints contradict each other: '{a} < {b}' "
                             f"cannot hold because {b} must not come after "
                             f"{a}.")


def build_schedule_data(task_slots, task_robots, constraints):
    """Builds the two constraint dictionaries a CSP needs.

    task_slots  : {task name: [slot numbers]}
    task_robots : {task name: [robot numbers]}
    constraints : [(task, op, task)] as returned by parse_precedence

    Returns (unary_constraints, precedence_constraints), see the module
    docstring for their exact shape.
    """
    unary_constraints = {
        SLOT_SPECIFIC: {t: list(s) for t, s in task_slots.items()},
        ROBOT_SPECIFIC: {t: list(r) for t, r in task_robots.items()},
    }
    precedence_constraints = {
        BEFORE: [(a, b) for a, op, b in constraints if op == "<"],
        SAME: [(a, b) for a, op, b in constraints if op == "="],
        BEFORE_OR_SAME: [(a, b) for a, op, b in constraints if op == "<="],
        DIFFERENT: [(a, b) for a, op, b in constraints if op == "!="],
    }
    return unary_constraints, precedence_constraints


class Module2UI(Module1UI):
    DEFAULT_TITLE_2 = "Module 2 - Robot Task Scheduling"
    def __init__(self, title=DEFAULT_TITLE_2,
                 row=DEFAULT_ROWS, column=DEFAULT_COLUMNS,
                 on_schedule=None, on_submit1=None,
                 on_generate_new_csp_instance=None):
        """on_schedule(slots, unary_constraints, precedence_constraints) is
        called on every successful Schedule click.
        on_submit1(map, selection) is called on every Submit click (UI.py).
        on_generate_new_csp_instance() is called on every click of the
        "Generate a new instance" button."""
        # These must exist before Module1UI.__init__ calls _build_ui()
        self.on_schedule = on_schedule
        self.on_generate_new_csp_instance = on_generate_new_csp_instance
        self.result_window = None           # Toplevel for the result table
        self.slot_vars = []
        self.task_vars = {}     # goal letter -> (robots StringVar, slots StringVar)
        self.constraints = None             # [(task, op, task)]
        self.slots = None                   # {slot number: duration}
        self.unary_constraints = None       # {"slot_specific", "robot_specific"}
        self.precedence_constraints = None  # {"before", "same", "before_or_same"}
        super().__init__(row, column, on_submit1=on_submit1)
        self.root.title(title)

    # ---------------------------------------------------------------- UI --
    def _build_ui(self):
        self._build_style()
        left = ttk.Frame(self.root)
        left.pack(side=tk.LEFT, fill=tk.Y, anchor="n")
        right = ttk.Frame(self.root)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, anchor="n")
        self._build_map_panel(left)
        self._build_schedule_panel(right)

    def _build_style(self):
        style = ttk.Style(self.root)
        style.configure("Bold.TLabelframe.Label", font=("Helvetica", 10, "bold"))

    def _build_map_panel(self, left):
        """Left side: grid-size controls, click modes, the map with row/column
        indices, the search settings + Submit button and the Results panel
        (everything UI.py has)."""
        top = ttk.Frame(left, padding=6)
        top.pack(side=tk.TOP, fill=tk.X)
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

        mode_box = ttk.LabelFrame(left, text="Customize the map", padding=4)
        mode_box.pack(side=tk.TOP, fill=tk.X, padx=6)
        self.mode = tk.StringVar(value="number")
        self.mode.trace_add("write", lambda *a: self._finish_entry())
        for text, val in MODES:
            ttk.Radiobutton(mode_box, text=text, value=val,
                            variable=self.mode).pack(side=tk.LEFT, padx=4)

        # fullscreen map: button, F11 toggles, Esc leaves
        self.is_fullscreen = False
        self.fullscreen_button = ttk.Button(mode_box, text="Fullscreen map",
                                            command=self._toggle_fullscreen)
        self.fullscreen_button.pack(side=tk.RIGHT, padx=4)
        self.root.bind("<F11>", lambda e: self._toggle_fullscreen())
        self.root.bind("<Escape>", self._on_escape)

        # Same map widget as UI.py: row / column index strips that follow the
        # scrolling, scrollbars for big maps, hover highlight, mouse wheel.
        #   corner | column numbers
        #   row nums | map canvas | vertical scrollbar
        #            | horizontal scrollbar
        map_frame = ttk.Frame(left)
        self.left_panel, self.map_frame = left, map_frame
        self.map_top_widgets = (top, mode_box)  # stay visible in fullscreen
        self.canvas = tk.Canvas(map_frame, bg=COLOR_BG, highlightthickness=0)
        self.col_header = tk.Canvas(map_frame, bg=COLOR_HDR_BG, width=1,
                                    height=HDR_H, highlightthickness=0)
        self.row_header = tk.Canvas(map_frame, bg=COLOR_HDR_BG, width=HDR_W,
                                    height=1, highlightthickness=0)
        corner = tk.Frame(map_frame, bg=COLOR_HDR_BG, width=HDR_W,
                          height=HDR_H)
        self.vbar = ttk.Scrollbar(map_frame, orient=tk.VERTICAL,
                                  command=self.canvas.yview)
        self.hbar = ttk.Scrollbar(map_frame, orient=tk.HORIZONTAL,
                                  command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=self._on_xscroll,
                              yscrollcommand=self._on_yscroll)
        corner.grid(row=0, column=0)
        self.col_header.grid(row=0, column=1, sticky="ew")
        self.row_header.grid(row=1, column=0, sticky="ns")
        self.canvas.grid(row=1, column=1)
        self.vbar.grid(row=1, column=2, sticky="ns")
        self.hbar.grid(row=2, column=1, sticky="ew")

        self.canvas.bind("<Configure>", self._update_scrollregion)
        self.canvas.bind("<Motion>", self._on_motion)               # highlight
        self.canvas.bind("<Leave>", lambda e: self._set_hover(None))
        self.canvas.bind("<Button-1>", self._on_click)
        for seq in ("<Button-2>", "<Button-3>"):
            self.canvas.bind(seq, self._on_erase_click)
        for w in (self.canvas, self.col_header, self.row_header):
            w.bind("<MouseWheel>", self._on_mousewheel)             # Win/macOS
            w.bind("<Button-4>", self._on_mousewheel)               # Linux up
            w.bind("<Button-5>", self._on_mousewheel)               # Linux down

        # search settings + Submit (same widgets / names as UI.py, because
        # the inherited _submit() reads them)
        sel = ttk.LabelFrame(left, text="Search settings", padding=6)
        ttk.Label(sel, text="Algorithm:").grid(row=0, column=0, sticky="e")
        self.algo_var = tk.StringVar(value=ALGORITHMS[0])
        ttk.Combobox(sel, textvariable=self.algo_var, values=ALGORITHMS,
                     state="readonly", width=8).grid(row=0, column=1, padx=4)
        ttk.Label(sel, text="Robot:").grid(row=0, column=2, sticky="e")
        self.robot_var = tk.StringVar()
        self.robot_box = ttk.Combobox(sel, textvariable=self.robot_var,
                                      state="readonly", width=8)
        self.robot_box.grid(row=0, column=3, padx=4)
        ttk.Label(sel, text="Goal:").grid(row=0, column=4, sticky="e")
        self.goal_var = tk.StringVar()
        self.goal_box = ttk.Combobox(sel, textvariable=self.goal_var,
                                     state="readonly", width=8)
        self.goal_box.grid(row=0, column=5, padx=4)
        self.goal_box.grid(row=0, column=5, padx=4)

        # NEW: show the details of the path search? (read by inherited _submit)
        self.details_var = tk.BooleanVar(value=False)
        details_box = ttk.LabelFrame(sel, text="Show search details", padding=(6, 0))
        details_box.grid(row=0, column=6, padx=(10, 2))
        ttk.Radiobutton(details_box, text="Yes", value=True,
                        variable=self.details_var).pack(side=tk.LEFT, padx=2)
        ttk.Radiobutton(details_box, text="No", value=False,
                        variable=self.details_var).pack(side=tk.LEFT, padx=2)

        ttk.Button(sel, text="Submit", command=self._submit).grid(
            row=0, column=7, padx=(10, 2))          # was column=6

        # submit status
        bottom = ttk.Frame(left, padding=6)
        self.status = tk.StringVar(value="Map not submitted yet.")
        ttk.Label(bottom, textvariable=self.status, wraplength=480,
                  justify=tk.LEFT).pack(side=tk.LEFT, padx=4)

        # results panel (filled by showResults)
        res = ttk.LabelFrame(left, text="Results", padding=6)
        self.results_text = tk.Text(res, height=6, width=62, wrap="word",
                                    state=tk.DISABLED, font=("Courier", 10))
        scroll = ttk.Scrollbar(res, command=self.results_text.yview)
        self.results_text.config(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Packing order matters (see UI.py): the bottom widgets are packed
        # first so a big map can never push them off the window.
        res.pack(side=tk.BOTTOM, fill=tk.BOTH, padx=6, pady=(0, 6))
        bottom.pack(side=tk.BOTTOM, fill=tk.X)
        sel.pack(side=tk.BOTTOM, fill=tk.X, padx=6)
        map_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=6, pady=6)

    # ------------------------------------------------------- fullscreen --
    def _toggle_fullscreen(self):
        """Switches between the normal window and a fullscreen map. The same
        map widgets are kept, so the grid, scrolling and editing still work."""
        self._finish_entry()
        left = self.left_panel
        entering = not self.is_fullscreen
        if entering:
            # remember how everything was packed (the order matters)
            self.saved_root = [(w, w.pack_info())
                               for w in self.root.pack_slaves()]
            self.saved_left = [(w, w.pack_info()) for w in left.pack_slaves()]
            for w, _ in self.saved_root:
                if w is not left:
                    w.pack_forget()         # hide the scheduling side
            for w, _ in self.saved_left:
                if w not in self.map_top_widgets and w is not self.map_frame:
                    w.pack_forget()         # hide settings / status / results
            left.pack_configure(fill=tk.BOTH, expand=True)
        else:
            for saved in (self.saved_left, self.saved_root):
                for w, _ in saved:
                    w.pack_forget()
                for w, info in saved:
                    w.pack(**info)

        # let the map canvas stretch with the window (or go back to fixed size)
        self.map_frame.grid_columnconfigure(1, weight=int(entering))
        self.map_frame.grid_rowconfigure(1, weight=int(entering))
        self.canvas.grid_configure(sticky="nsew" if entering else "")

        self.is_fullscreen = entering
        self.root.attributes("-fullscreen", entering)
        self.fullscreen_button.config(
            text="Exit fullscreen (Esc)" if entering else "Fullscreen map")

    def _on_escape(self, event):
        # Esc typed in a text box belongs to that box, not to the window
        if isinstance(event.widget, (str, tk.Entry)):
            return
        if self.is_fullscreen:
            self._toggle_fullscreen()

    def _build_schedule_panel(self, right):
        """Right side: time slots, tasks, precedence constraints, Schedule
        button and the confirmation panel."""
        # time slots (left column) and tasks (right column) side by side
        columns = ttk.Frame(right)
        columns.pack(side=tk.TOP, fill=tk.X)

        # time slots
        slot_box = ttk.LabelFrame(columns, text="Time slots", padding=6,
                                  style="Bold.TLabelframe")
        slot_box.pack(side=tk.LEFT, fill=tk.Y, anchor="n", padx=(6, 0),
                      pady=(6, 0))
        slot_holder, self.slot_canvas, self.slot_frame = \
            self._make_scrollable(slot_box, SCROLL_H, fit_width=True)
        slot_holder.pack(side=tk.TOP, fill=tk.X)
        btns = ttk.Frame(slot_box)
        btns.pack(side=tk.TOP, fill=tk.X, pady=(4, 0))
        ttk.Button(btns, text="Add slot", command=self._add_slot).pack(
            side=tk.LEFT)
        ttk.Button(btns, text="Remove last slot",
                   command=self._remove_slot).pack(side=tk.LEFT, padx=4)
        self.slot_vars = [tk.StringVar(value=DEFAULT_SLOT_MINUTES)
                          for _ in range(DEFAULT_SLOT_COUNT)]
        self._render_slots()

        # tasks (one per pickup location) - scrollable
        task_box = ttk.LabelFrame(columns, text="Task specific constraints",
                                  padding=6, style="Bold.TLabelframe")
        task_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6,
                      pady=(6, 0))
        self.task_hint = tk.StringVar()
        ttk.Label(task_box, textvariable=self.task_hint,
                  justify=tk.LEFT).pack(side=tk.TOP, anchor="w")
        holder, self.task_canvas, self.task_frame = \
            self._make_scrollable(task_box, SCROLL_H)
        holder.pack(side=tk.TOP, fill=tk.X)

        # precedence constraints between tasks - one free-text box
        prec_box = ttk.LabelFrame(right, text="Precedence constraints",
                                  padding=6, style="Bold.TLabelframe")
        prec_box.pack(side=tk.TOP, fill=tk.X, padx=6, pady=(6, 0))
        self.prec_hint = tk.StringVar()
        ttk.Label(prec_box, textvariable=self.prec_hint,
                  justify=tk.LEFT).pack(side=tk.TOP, anchor="w")
        self.prec_text = tk.Text(prec_box, height=3, width=60, wrap="word",
                                 font=("Courier", 10))
        self.prec_text.pack(side=tk.TOP, fill=tk.X, pady=(2, 0))
        self.prec_text.bind("<KeyRelease>", self._on_constraints_edited)
        self.prec_check = tk.StringVar()
        self.prec_check_label = ttk.Label(prec_box,
                                          textvariable=self.prec_check)
        self.prec_check_label.pack(side=tk.TOP, anchor="w")

        # which CSP algorithm Schedule runs
        algo_box = ttk.LabelFrame(right, text="Scheduling settings",
                                  padding=6, style="Bold.TLabelframe")
        algo_box.pack(side=tk.TOP, fill=tk.X, padx=6, pady=(6, 0))
        ttk.Label(algo_box, text="Algorithm:").pack(side=tk.LEFT)
        self.sched_algo_var = tk.StringVar(value=SCHEDULING_ALGORITHMS[0])
        algo_list = ttk.Combobox(algo_box, textvariable=self.sched_algo_var,
                                 values=SCHEDULING_ALGORITHMS,
                                 state="readonly", width=26)
        algo_list.pack(side=tk.LEFT, padx=4)
        algo_list.bind("<<ComboboxSelected>>",
                       lambda e: self._mark_changed())

        # schedule button + status
        bottom = ttk.Frame(right, padding=6)
        bottom.pack(side=tk.TOP, fill=tk.X)
        ttk.Button(bottom, text="Schedule", command=self._schedule).pack(
            side=tk.LEFT)

        # disabled until the first successful Schedule click (see _schedule)
        self.generate_button = ttk.Button(
            bottom, text="Generate a new instance", state=tk.DISABLED,
            command=self._generate_new_instance)
        self.generate_button.pack(side=tk.LEFT, padx=(6, 0))
        
        # NEW: show the details of the CSP solving?
        self.sched_details_var = tk.BooleanVar(value=False)
        sdetails = ttk.LabelFrame(bottom, text="Show scheduling details", padding=(6, 0))
        sdetails.pack(side=tk.LEFT, padx=(10, 0))
        ttk.Radiobutton(sdetails, text="Yes", value=True,
                        variable=self.sched_details_var).pack(side=tk.LEFT, padx=2)
        ttk.Radiobutton(sdetails, text="No", value=False,
                        variable=self.sched_details_var).pack(side=tk.LEFT, padx=2)
        
        self.sched_status = tk.StringVar(value="Not scheduled yet.")
        # on its own line, so the buttons can not push it out of the window
        ttk.Label(right, textvariable=self.sched_status, wraplength=420,
                  justify=tk.LEFT).pack(side=tk.TOP, anchor="w", padx=6)

        # (the scheduling result table lives in its own window, see
        #  _ensure_result_window / showSchedulingResult)

        # results panel (confirmation)
        res = ttk.LabelFrame(right, text="Confirmation", padding=6)
        res.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=6, pady=(0, 6))
        self.confirm_text = tk.Text(res, height=11, width=60, wrap="word",
                                    state=tk.DISABLED, font=("Courier", 10))
        scroll = ttk.Scrollbar(res, command=self.confirm_text.yview)
        self.confirm_text.config(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.confirm_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    # ----------------------------------------------------------- drawing --
    # _draw_headers, _update_scrollregion, hover and scrolling are inherited
    # from Module1UI unchanged; only the visible area is made smaller so
    # the map and the scheduling panel fit side by side.
    def _redraw(self):
        super()._redraw()
        full_w, full_h = self._full_size
        self.canvas.config(width=min(full_w, VIEW_W), height=min(full_h, VIEW_H))

    # ------------------------------------------------- scrollable lists --
    def _make_scrollable(self, parent, height, fit_width=False):
        """Builds a fixed-height, vertically scrollable area inside `parent`.
        Returns (holder, canvas, inner): pack/grid `holder` yourself and put
        the content into `inner`.  The area never grows with its content, so
        it can not push the other panels around; a scrollbar and the mouse
        wheel (while the pointer is over the area) scroll it instead.
        fit_width=True makes the area exactly as wide as its content."""
        holder = ttk.Frame(parent)
        canvas = tk.Canvas(holder, height=height, highlightthickness=0,
                           yscrollincrement=20)
        bar = ttk.Scrollbar(holder, orient=tk.VERTICAL, command=canvas.yview)
        canvas.config(yscrollcommand=bar.set)
        bar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        inner = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=inner, anchor="nw")

        def on_inner_resize(event):
            canvas.config(scrollregion=canvas.bbox("all"))
            if fit_width:
                canvas.config(width=inner.winfo_reqwidth())
        inner.bind("<Configure>", on_inner_resize)

        def on_wheel(event):
            if canvas.yview() == (0.0, 1.0):        # everything is visible
                return
            if event.num == 4:                      # Linux wheel up
                step = -1
            elif event.num == 5:                    # Linux wheel down
                step = 1
            else:                                   # Windows / macOS
                step = -1 if event.delta > 0 else 1
            canvas.yview_scroll(step, "units")

        def on_enter(event):
            for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                canvas.bind_all(seq, on_wheel)

        def on_leave(event):
            under = holder.winfo_containing(event.x_root, event.y_root)
            if under is not None and str(under).startswith(str(holder)):
                return                              # moved onto a child widget
            for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                canvas.unbind_all(seq)

        holder.bind("<Enter>", on_enter)
        holder.bind("<Leave>", on_leave)
        return holder, canvas, inner

    # ------------------------------------------------------------- slots --
    def _render_slots(self):
        for w in self.slot_frame.winfo_children():
            w.destroy()
        ttk.Label(self.slot_frame, text="Slot").grid(row=0, column=0, padx=4)
        ttk.Label(self.slot_frame, text="Duration (minutes)").grid(
            row=0, column=1, padx=4)
        for i, var in enumerate(self.slot_vars, start=1):
            ttk.Label(self.slot_frame, text=f"Slot {i}").grid(
                row=i, column=0, sticky="w", padx=4, pady=1)
            e = ttk.Entry(self.slot_frame, textvariable=var, width=10,
                          justify="center")
            e.grid(row=i, column=1, padx=4, pady=1)
            e.bind("<KeyRelease>", lambda ev: self._mark_changed())

    def _add_slot(self):
        self.slot_vars.append(tk.StringVar(value=DEFAULT_SLOT_MINUTES))
        self._render_slots()
        self._mark_changed()
        self.root.after_idle(lambda: self.slot_canvas.yview_moveto(1.0))

    def _remove_slot(self):
        if self.slot_vars:
            self.slot_vars.pop()
            self._render_slots()
            self._mark_changed()

    # ------------------------------------------------------------- tasks --
    def _refresh_choices(self):
        """Called by the base class after every map edit. Refreshes the
        Robot / Goal drop-downs of the left side (UI.py behaviour) and
        rebuilds the task rows of the right side. Typed constraints are kept
        for tasks that still exist."""
        super()._refresh_choices()

        letters = sorted(self.pickups.values())
        robots = sorted(self.robots.values())

        # drop tasks whose pickup location disappeared, add new ones
        self.task_vars = {l: v for l, v in self.task_vars.items()
                          if l in letters}
        for l in letters:
            if l not in self.task_vars:
                self.task_vars[l] = (tk.StringVar(), tk.StringVar())

        self.task_hint.set(
            "Robots on the map: "
            + (", ".join(map(str, robots)) if robots else "none")
            + "\nType numbers separated by commas, e.g.  1, 3"
            "\nLeave a box empty to allow all.")

        if len(letters) >= 3:
            example = f"{letters[0]} < {letters[1]} <= {letters[2]}"
        elif len(letters) == 2:
            example = f"{letters[0]} < {letters[1]}"
        else:
            example = "A < B <= C"
        self.prec_hint.set(
            "Tasks: " + (", ".join(letters) if letters else "none")
            + "\n<  strictly earlier slot    <=  same or earlier slot"
            "    =  same slot    !=  different slot"
            f"\nSeparate with commas or new lines; chains work:  {example}")
        self._on_constraints_edited(mark=False)

        for w in self.task_frame.winfo_children():
            w.destroy()
        if not letters:
            ttk.Label(self.task_frame,
                      text="Place pickup locations on the map to create "
                           "tasks.").grid(row=0, column=0, padx=4, pady=4)
            return
        ttk.Label(self.task_frame, text="Task").grid(row=0, column=0, padx=4)
        ttk.Label(self.task_frame, text="Possible robots").grid(
            row=0, column=1, padx=4)
        ttk.Label(self.task_frame, text="Possible slots").grid(
            row=0, column=2, padx=4)
        for i, l in enumerate(letters, start=1):
            rv, sv = self.task_vars[l]
            ttk.Label(self.task_frame, text=f"Task {l}").grid(
                row=i, column=0, sticky="w", padx=4, pady=1)
            for col, var in ((1, rv), (2, sv)):
                e = ttk.Entry(self.task_frame, textvariable=var, width=14)
                e.grid(row=i, column=col, padx=4, pady=1)
                e.bind("<KeyRelease>", lambda ev: self._mark_changed())

    # ------------------------------------------------------- constraints --
    def _constraint_source(self):
        return self.prec_text.get("1.0", tk.END)

    def _on_constraints_edited(self, event=None, mark=True):
        """Live check of the typed constraints (shown under the box)."""
        try:
            found = parse_precedence(self._constraint_source(),
                                     self.pickups.values())
        except ValueError as err:
            self.prec_check.set(f"\u2717 {err}")
            self.prec_check_label.config(foreground="#b00020")
        else:
            self.prec_check.set(f"\u2713 {len(found)} constraint(s) understood"
                                if found else "")
            self.prec_check_label.config(foreground="#1b7f3b")
        if mark and event is not None:
            self._mark_changed()

    # ------------------------------------------------------------ status --
    def _mark_changed(self):
        self.sched_status.set("Input changed - press Schedule to confirm.")

    def _after_edit(self):
        """Map edit: the base class redraws, refreshes the choices, clears the
        Results panel and asks for a new Submit; the schedule side also
        has to be confirmed again."""
        super()._after_edit()
        self.clearConfirmation()
        self._mark_changed()

    def clearConfirmation(self):
        """Empties the Confirmation panel."""
        t = self.confirm_text
        t.config(state=tk.NORMAL)
        t.delete("1.0", tk.END)
        t.config(state=tk.DISABLED)

    # ---------------------------------------------------------- schedule --
    @staticmethod
    def _parse_numbers(text, valid, what, task):
        """'1, 3' -> [1, 3]. Empty text -> every valid number."""
        text = text.strip()
        if not text:
            return sorted(valid)
        result = []
        for part in text.replace(";", ",").replace(" ", ",").split(","):
            if not part:
                continue
            try:
                n = int(part)
            except ValueError:
                raise ValueError(f"Task {task}: '{part}' is not a number.")
            if n not in valid:
                raise ValueError(f"Task {task}: {what} {n} does not exist.")
            if n not in result:
                result.append(n)
        return sorted(result)

    def _schedule(self):
        self._finish_entry()
        if not self.robots:
            messagebox.showwarning("Missing robot",
                                   "Place at least one robot start square.")
            return
        if not self.pickups:
            messagebox.showwarning("Missing task",
                                   "Place at least one pickup location.")
            return

        # ---- slots:  {slot_number: duration}
        if not self.slot_vars:
            messagebox.showwarning("Missing slot", "Add at least one slot.")
            return
        slots = {}
        for i, var in enumerate(self.slot_vars, start=1):
            try:
                duration = int(var.get().strip())
                if duration <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Invalid duration",
                    f"Slot {i}: duration must be a positive whole number "
                    f"of minutes.")
                return
            slots[i] = duration

        # ---- unary (task specific) constraints
        robot_numbers = set(self.robots.values())
        slot_numbers = set(slots)
        task_names = sorted(self.pickups.values())
        task_slots, task_robots = {}, {}
        try:
            for name in task_names:
                rv, sv = self.task_vars[name]
                task_robots[name] = self._parse_numbers(
                    rv.get(), robot_numbers, "robot", name)
                task_slots[name] = self._parse_numbers(
                    sv.get(), slot_numbers, "slot", name)
        except ValueError as err:
            messagebox.showerror("Invalid task constraint", str(err))
            return

        # ---- precedence constraints
        try:
            constraints = parse_precedence(self._constraint_source(),
                                           task_names)
        except ValueError as err:
            messagebox.showerror("Invalid precedence constraint", str(err))
            return

        # ---- map: always rebuilt from the current grid, so it is never
        # None (Submit not clicked yet) and never out of date
        self._build_map()
        
        self.slots = slots
        self.constraints = constraints
        self.unary_constraints, self.precedence_constraints = \
            build_schedule_data(task_slots, task_robots, constraints)

        self.generate_button.config(state=tk.NORMAL)

        self.showSchedule()
        self.sched_status.set("Review the slots, tasks and constraints below.")

        if self.on_schedule is not None:
            result = self.on_schedule(
                self.map,
                self.slots,
                self.unary_constraints,
                self.precedence_constraints,
                self.sched_algo_var.get(),
                self.sched_details_var.get())
            if result is None:              # algorithm not available yet
                self.clearSchedulingResult()
                messagebox.showinfo(
                "Not available",
                f"{self.sched_algo_var.get()} has not been implemented yet.")
                return
            self.showSchedulingResult(result)

    def _generate_new_instance(self):
        if self.on_generate_new_csp_instance is not None:
            self.on_generate_new_csp_instance()

    # ------------------------------------------------------ confirmation --
    def showSchedule(self):
        """Displays the slots, the tasks, the precedence constraints and the
        three dictionaries built by the last Schedule click in the
        Confirmation panel."""
        slots = self.slots
        unary = self.unary_constraints
        precedence = self.precedence_constraints
        constraints = self.constraints

        t = self.confirm_text
        t.config(state=tk.NORMAL)
        t.delete("1.0", tk.END)
        t.tag_configure("title", font=("Courier", 10, "bold"))

        t.insert(tk.END, f"SLOTS ({len(slots)})\n", "title")
        for number, duration in slots.items():
            t.insert(tk.END, f"Slot {number}: {duration} minutes\n")

        names = list(unary["slot_specific"])
        t.insert(tk.END, f"\nTASKS ({len(names)})\n", "title")
        for name in names:
            t.insert(tk.END,
                     f"Task {name}: "
                     f"robots={unary['robot_specific'][name]}, "
                     f"slots={unary['slot_specific'][name]}\n")

        t.insert(tk.END, f"\nPRECEDENCE CONSTRAINTS ({len(constraints)})\n",
                 "title")
        meaning = {"<": "strictly before", "<=": "before or same slot as",
                   "=": "same slot as", "!=": "different slot as"}
        for a, op, b in constraints:
            t.insert(tk.END, f"{a} {op} {b}   (Task {a} is {meaning[op]} "
                             f"Task {b})\n")
        if not constraints:
            t.insert(tk.END, "none\n")

        t.insert(tk.END, "\nSCHEDULING DATA\n", "title")
        t.insert(tk.END, "slots =\n" + pprint.pformat(slots, width=58) + "\n")
        t.insert(tk.END, "unary_constraints =\n"
                 + pprint.pformat(unary, width=58) + "\n")
        t.insert(tk.END, "precedence_constraints =\n"
                 + pprint.pformat(precedence, width=58) + "\n")
        t.config(state=tk.DISABLED)

        # print("--- Slots:", slots)
        # print("--- Unary constraints:")
        # pprint.pprint(unary)
        # print("--- Precedence constraints:")
        # pprint.pprint(precedence)


    # ------------------------------------------------- scheduling result --
    @staticmethod
    def _assignments(entry):
        """One schedule value -> list of (task, slot, duration, cost).
        Accepts a single 4-tuple or a list of 4-tuples."""
        if entry is None:
            return []
        if (isinstance(entry, tuple) and len(entry) == 4
                and not isinstance(entry[0], (tuple, list))):
            return [entry]
        return [tuple(e) for e in entry]

    def _ensure_result_window(self):
        """Creates the separate 'Scheduling result' window if it does not
        exist (or was closed) and brings it to the front."""
        win = self.result_window
        if win is not None and win.winfo_exists():
            win.deiconify()
            win.lift()
            return
        win = tk.Toplevel(self.root)
        win.title("Scheduling result")
        win.geometry("640x380")
        win.minsize(360, 220)
        self.result_window = win

        body = ttk.Frame(win, padding=8)
        body.pack(fill=tk.BOTH, expand=True)
        self.result_header = ttk.Frame(body)
        self.result_header.pack(side=tk.TOP, fill=tk.X)

        self.result_stats = tk.StringVar(master=win)
        ttk.Label(body, textvariable=self.result_stats,
                  foreground=COLOR_MUTED).pack(side=tk.BOTTOM, anchor="w",
                                               pady=(4, 0))

        holder = ttk.Frame(body)
        holder.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(4, 0))
        rcanvas = tk.Canvas(holder, highlightthickness=0)
        rv = ttk.Scrollbar(holder, orient=tk.VERTICAL, command=rcanvas.yview)
        rh = ttk.Scrollbar(holder, orient=tk.HORIZONTAL,
                           command=rcanvas.xview)
        rcanvas.config(xscrollcommand=rh.set, yscrollcommand=rv.set)
        rh.pack(side=tk.BOTTOM, fill=tk.X)
        rv.pack(side=tk.RIGHT, fill=tk.Y)
        rcanvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.result_grid = ttk.Frame(rcanvas)
        rcanvas.create_window((0, 0), window=self.result_grid, anchor="nw")
        self.result_grid.bind(
            "<Configure>",
            lambda e: rcanvas.config(scrollregion=rcanvas.bbox("all")))

    def clearSchedulingResult(self):
        win = self.result_window
        if win is None or not win.winfo_exists():
            return
        for w in (*self.result_header.winfo_children(),
                  *self.result_grid.winfo_children()):
            w.destroy()
        self.result_stats.set("")

    def _result_cell(self, row, col, title, subtitle, bg, border, fg="black"):
        cell = tk.Frame(self.result_grid, bg=bg, highlightbackground=border,
                        highlightthickness=1)
        cell.grid(row=row, column=col, padx=3, pady=3, sticky="nsew")
        tk.Label(cell, text=title, bg=bg, fg=fg,
                 font=("Helvetica", 10, "bold")).pack(
            pady=(4, 0) if subtitle else 4)
        if subtitle:
            tk.Label(cell, text=subtitle, bg=bg, fg=fg,
                     font=("Helvetica", 9)).pack(pady=(0, 4))

    def showSchedulingResult(self, result):
        """Draws a SchedulingResult as a robot x slot table.
        result.schedule: {robot number: [(task, slot, duration, cost), ...]}
        Shown in its own window."""
        self._ensure_result_window()
        self.clearSchedulingResult()

        placed = {}                          # (robot, slot) -> (task, cost)
        durations = dict(self.slots or {})   # slot -> duration
        for robot, assignments in result.schedule.items():
            for task, slot, duration, cost in assignments:
                placed[(robot, slot)] = (task, cost)
                durations.setdefault(slot, duration)
        done = len({task for task, _ in placed.values()})

        ok = result.feasible
        ttk.Label(self.result_header,
                text="Feasible assignment" if ok else "No feasible assignment",
                foreground=COLOR_OK if ok else COLOR_BAD,
                font=("Helvetica", 11, "bold")).pack(side=tk.LEFT)
        ttk.Label(self.result_header,
                text=f"   |   {done} of {len(self.pickups)} tasks",
                font=("Helvetica", 11)).pack(side=tk.LEFT)

        self.result_stats.set(
            f"Backtracks: {result.numBacktracks}    "
            f"Recursive calls: {result.numRecursiveCalls}    "
            f"Runtime: {result.runtime:.4f} ms")

        if not placed:
            ttk.Label(self.result_grid,
                    text="No task could be assigned.").grid(padx=4, pady=4)
            return

        robots = sorted(set(self.robots.values()) | set(result.schedule))
        slot_numbers = sorted(durations)
        g = self.result_grid

        ttk.Label(g, text="Robot", font=("Helvetica", 10, "bold")).grid(
            row=0, column=0, rowspan=2, padx=8)
        for c, s in enumerate(slot_numbers, start=1):
            g.grid_columnconfigure(c, minsize=95, uniform="slot")
            ttk.Label(g, text=f"Slot {s}", font=("Helvetica", 10, "bold"),
                    anchor="center").grid(row=0, column=c, sticky="ew")
            ttk.Label(g, text=f"{durations[s]:g} min", foreground=COLOR_MUTED,
                    anchor="center").grid(row=1, column=c, sticky="ew")

        for r, robot in enumerate(robots, start=2):
            ttk.Label(g, text=f"R{robot}", font=("Helvetica", 10, "bold")).grid(
                row=r, column=0, padx=8)
            for c, s in enumerate(slot_numbers, start=1):
                if (robot, s) in placed:
                    task, cost = placed[(robot, s)]
                    self._result_cell(r, c, f"Task {task}", f"{cost:g} min",
                                    COLOR_TASK_BG, COLOR_TASK_BORDER)
                else:
                    self._result_cell(r, c, "Idle", "", COLOR_IDLE_BG,
                                    COLOR_IDLE_BORDER, COLOR_MUTED)
                    
    # --- public accessors ---------------------------------------------------
    # getMap() and getSelection() are inherited from Module1UI: they hold
    # the objects created by the last Submit click.
    def getSlots(self):
        """{slot_number: duration} from the last Schedule click (or None)."""
        return self.slots

    def getUnaryConstraints(self):
        """{"slot_specific": {task: [slots]}, "robot_specific": {task:
        [robots]}} from the last Schedule click (or None)."""
        return self.unary_constraints

    def getPrecedenceConstraints(self):
        """{"before": [(T1, T2)], "same": [(T1, T2)], "before_or_same":
        [(T1, T2)]} from the last Schedule click (or None)."""
        return self.precedence_constraints

    def getScheduleData(self):
        """(slots, unary_constraints, precedence_constraints) from the last
        Schedule click, or None before the first click."""
        if self.slots is None:
            return None
        return (self.slots, self.unary_constraints,
                self.precedence_constraints)

    def run(self):
        """Blocks until the window is closed. Returns
        (map, selection, slots, unary_constraints, precedence_constraints):
        map / selection from the last Submit click, the other three from the
        last Schedule click (None for anything that was never clicked)."""
        self.root.mainloop()
        data = self.getScheduleData() or (None,) * 3
        return (self.getMap(), self.getSelection(), *data)


if __name__ == "__main__":
    Module2UI().run()