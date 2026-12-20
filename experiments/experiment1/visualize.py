"""
Vẽ biểu đồ cột nhóm (grouped bar chart) cho Experiment 1.

Mỗi biểu đồ = 1 chỉ số (Moves / Cost / Expanded / Runtime).
Mỗi nhóm cột = 1 test case, trong nhóm có 5 cột = BFS, DFS, UCS, Greedy, A*.

Định dạng CSV (mỗi test case một cặp robot/goal, 5 test case, mỗi case 5 thuật toán):
    Test case,Robot,Goal,Algorithm,Path Found,Moves,Oneway Cost (min),Expanded,Runtime (ms)

Cách dùng:
    python plot_exp1.py reachable_uni_costs.csv
    python visualize.py reachable_non_uni_costs.csv reachable_uni_costs.csv unreachable_non_uni_costs.csv unreachable_uni_costs.csv
    python plot_exp1.py file.csv --out charts --linear --dpi 200   (--linear: tắt trục log, dùng trục tuyến tính)

Với mỗi file đầu vào, kết quả lưu trong <out>/<tên file>/ :
    <tên file>_all_metrics.png  (tổng hợp)
    <tên file>_moves.png, _oneway_cost.png, _expanded.png, _runtime.png

Ghi chú:
  * File có Path Found = No (unreachable): Moves = 0 và Cost = inf không có ý
    nghĩa, nên chỉ vẽ Expanded và Runtime.
  * Nếu một test case có nhiều cặp (robot, goal) (file gốc exp1_results.csv),
    giá trị được lấy trung bình trên các cặp có đường đi.
  * Nhãn mỗi nhóm chỉ là kích thước bản đồ (ví dụ 7x10, 40x40).
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ALGORITHMS = ["BFS", "DFS", "UCS", "Greedy", "A*"]
COLORS = ["#4C78A8", "#F58518", "#54A24B", "#E45756", "#B279A7"]
MAX_CASES = 5

# (cột trong CSV, tiêu đề, nhãn trục y, mặc định dùng trục log?, chỉ cho case reachable?)
METRICS = [
    ("Moves", "Number of moves", "Moves (log)", True, True),
    ("Oneway Cost (min)", "One-way travel cost", "Cost (min, log)", True, True),
    ("Expanded", "Expanded nodes", "Expanded nodes (log)", True, False),
    ("Runtime (ms)", "Runtime", "Runtime (ms, log)", True, False),
]


def load(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    missing = {"Test case", "Robot", "Goal", "Algorithm", "Path Found", "Moves",
               "Oneway Cost (min)", "Expanded", "Runtime (ms)"} - set(df.columns)
    if missing:
        raise SystemExit(f"{path}: thiếu cột {sorted(missing)}")
    df = df.dropna(subset=["Test case"])
    df["Algorithm"] = df["Algorithm"].str.strip()
    return df


def short_label(name: str, sub: pd.DataFrame) -> str:
    """'TC7_40x40_non_uniform_cost' -> '40x40' (chỉ hiện kích thước bản đồ)"""
    return name.split("_")[1]


def build_tables(df: pd.DataFrame, cases: list[str]):
    """Trả về (tables, labels, any_reachable). tables[col] = DataFrame index=case, cột=thuật toán."""
    labels, tables = [], {m[0]: [] for m in METRICS}
    any_reachable = False
    for case in cases:
        sub = df[df["Test case"] == case]
        reach = sub[sub["Path Found"].str.strip() == "Yes"]
        any_reachable |= not reach.empty
        for col, *_rest in METRICS:
            # reachable: chỉ dùng các cặp có đường đi; unreachable: dùng toàn bộ
            use = reach if not reach.empty else sub
            tables[col].append(use.groupby("Algorithm")[col].mean().reindex(ALGORITHMS))
        labels.append(short_label(case, sub))
    tables = {c: pd.DataFrame(rows, index=cases) for c, rows in tables.items()}
    return tables, labels, any_reachable


def draw(ax, table, title, ylabel, log, labels):
    n_groups, n_algo = len(table), len(ALGORITHMS)
    width = 0.8 / n_algo
    x = np.arange(n_groups)
    for i, algo in enumerate(ALGORITHMS):
        ax.bar(x + (i - (n_algo - 1) / 2) * width, table[algo].values, width,
               label=algo, color=COLORS[i], edgecolor="white", linewidth=0.5)
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Map size")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    if log:
        # log scale để thấy rõ cả giá trị nhỏ lẫn lớn; nếu có giá trị 0
        # (start = goal) thì dùng symlog vì log không biểu diễn được 0
        if (table.values > 0).all():
            ax.set_yscale("log")
        else:
            ax.set_yscale("symlog", linthresh=1)
    ax.grid(axis="y", linestyle="--", alpha=0.4, which="major")
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def process(csv_path: str, out_root: Path, linear: bool, dpi: int):
    df = load(csv_path)
    cases = list(dict.fromkeys(df["Test case"]))  # giữ thứ tự xuất hiện trong file
    if len(cases) > MAX_CASES:
        print(f"[!] {csv_path}: có {len(cases)} test case, chỉ dùng {MAX_CASES} case đầu tiên.")
        cases = cases[:MAX_CASES]
    tables, labels, any_reachable = build_tables(df, cases)

    metrics = [m for m in METRICS if any_reachable or not m[4]]
    stem = Path(csv_path).stem
    out = out_root / stem
    out.mkdir(parents=True, exist_ok=True)
    note = ("reachable goals" if any_reachable else "unreachable goals, search exhausts the map")

    for col, title, ylabel, log, _ in metrics:
        fig, ax = plt.subplots(figsize=(9, 5.4))
        draw(ax, tables[col], title, ylabel, log and not linear, labels)
        ax.legend(title="Algorithm", ncol=5, loc="upper center",
                  bbox_to_anchor=(0.5, -0.24), frameon=False)
        fig.suptitle(f"{title} — {note}", fontsize=11, fontweight="bold")
        fig.tight_layout()
        name = col.split(" (")[0].lower().replace(" ", "_")
        fig.savefig(out / f"{stem}_{name}.png", dpi=dpi, bbox_inches="tight")
        plt.close(fig)

    ncols = 2
    nrows = int(np.ceil(len(metrics) / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(15, 5.2 * nrows), squeeze=False)
    for ax, (col, title, ylabel, log, _) in zip(axes.flat, metrics):
        draw(ax, tables[col], title, ylabel, log and not linear, labels)
    for ax in list(axes.flat)[len(metrics):]:
        ax.set_visible(False)
    handles, names = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, names, title="Algorithm", ncol=5, loc="lower center", frameon=False)
    fig.suptitle(f"Experiment 1 — general search comparison ({note})",
                 fontsize=14, fontweight="bold")
    fig.tight_layout(rect=(0, 0.07, 1, 0.96))
    fig.savefig(out / f"{stem}_all_metrics.png", dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"{csv_path}: {len(cases)} test case -> {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", nargs="+", help="một hoặc nhiều file CSV kết quả")
    ap.add_argument("--out", default="charts", help="thư mục gốc chứa biểu đồ")
    ap.add_argument("--linear", action="store_true", help="dùng trục tuyến tính cho mọi biểu đồ")
    ap.add_argument("--dpi", type=int, default=200)
    args = ap.parse_args()
    for path in args.csv:
        process(path, Path(args.out), args.linear, args.dpi)


if __name__ == "__main__":
    main()