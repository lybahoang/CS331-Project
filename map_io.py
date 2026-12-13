import json, os, random
from collections import deque
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))

from include.Map import *                 # chỉnh theo tên file chứa class Map của bạn

MAP_DIR = "map_presets"
SIZES = [5, 10, 15, 20, 30]
PRESETS_PER_SIZE = 5
# size -> (số robot, số pickup); chỉnh tuỳ ý
CONFIG = {5: (1, 2), 10: (2, 3), 15: (2, 4), 20: (3, 5), 30: (3, 6)}
BLOCK_RATIO, COST_RATIO, MAX_COST = 0.20, 0.30, 9

# ---------- Map <-> dict ----------
def map_to_dict(m):
    return {
        "rows": m.rows, "columns": m.columns,
        "blockedCells": [list(c) for c in m.blockedCells],
        "robotPositions": {str(k): list(v) for k, v in m.robotPositions.items()},
        "pickupPositions": {k: list(v) for k, v in m.pickupPositions.items()},
        "cellCosts": [[r, c, v] for (r, c), v in m.costs.items() if v != 1],
    }

def dict_to_map(d):
    return Map(
        d["rows"], d["columns"],
        [tuple(c) for c in d["blockedCells"]],
        {int(k): tuple(v) for k, v in d["robotPositions"].items()},
        {k: tuple(v) for k, v in d["pickupPositions"].items()},
        {(r, c): v for r, c, v in d["cellCosts"]},
    )

# ---------- file I/O ----------
def preset_path(n, idx):
    return os.path.join(MAP_DIR, f"map_{n}x{n}_{idx}.json")

def save_map(path, m):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(map_to_dict(m), f)

def load_map(path):
    with open(path, encoding="utf-8") as f:
        return dict_to_map(json.load(f))

def load_preset(n, idx):
    return load_map(preset_path(n, idx))

# ---------- kiểm tra ----------
def _reachable(m, start):
    seen, q = {start}, deque([start])
    while q:
        r, c = q.popleft()
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nxt = (r + dr, c + dc)
            if nxt in m.costs and nxt not in seen:      # costs chỉ chứa ô không bị chặn
                seen.add(nxt); q.append(nxt)
    return seen

def validate(m):
    """Mỗi robot phải tới được mọi pickup."""
    for rpos in m.robotPositions.values():
        reach = _reachable(m, rpos)
        if any(p not in reach for p in m.pickupPositions.values()):
            return False
    return True

# ---------- sinh preset ----------
def generate_one(n, idx):
    rng = random.Random(n * 1000 + idx)                  # seed cố định
    n_robots, n_pickups = CONFIG[n]
    cells = [(r, c) for r in range(n) for c in range(n)]
    while True:
        special = rng.sample(cells, n_robots + n_pickups)
        robots = {k + 1: special[k] for k in range(n_robots)}
        pickups = {chr(65 + j): special[n_robots + j] for j in range(n_pickups)}
        others = [c for c in cells if c not in special]
        blocked = [c for c in others if rng.random() < BLOCK_RATIO]
        free = [c for c in others if c not in set(blocked)]
        costs = {c: rng.randint(2, MAX_COST) for c in free if rng.random() < COST_RATIO}
        m = Map(n, n, blocked, robots, pickups, costs)
        if validate(m):
            return m

def generate_presets():
    for n in SIZES:
        for i in range(1, PRESETS_PER_SIZE + 1):
            save_map(preset_path(n, i), generate_one(n, i))
    print("Created", len(SIZES) * PRESETS_PER_SIZE, "maps in", MAP_DIR)

if __name__ == "__main__":
    generate_presets()