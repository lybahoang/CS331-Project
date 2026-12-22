"""Ve line graph cho thi nghiem 1.

Cach chay:  python plot_exp1.py [processed_exp1_results.xlsx] [thu_muc_hinh]
Can:        pip install pandas openpyxl matplotlib
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter, NullFormatter

# Net ve / marker giam dan de cac duong trung nhau van nhin thay
STYLES = {
    # "BFS":    dict(color="#005AB5", marker="o", ls="-",  lw=6.5, ms=15),
    # "DFS":    dict(color="#D55E00", marker="s", ls="-",  lw=4.5, ms=10),
    # "UCS":    dict(color="#B22222", marker="^", ls="-",  lw=3.0, ms=9),
    # "Greedy": dict(color="#CC79A7", marker="D", ls="--", lw=2.2, ms=6),
    # "A*":     dict(color="#000000", marker="x", ls="--",  lw=1.8, ms=7),
    "BFS":    dict(color="#005AB5", ls="-",  lw=6.5),
    "DFS":    dict(color="#D55E00", ls="-",  lw=4.5),
    "UCS":    dict(color="#B22222", ls="-",  lw=3.0),
    "Greedy": dict(color="#997700", ls="--", lw=2.3),
    "A*":     dict(color="#000000", ls="--",  lw=1.8),
}
METRICS = {  # cot -> (ten ngan, nhan truc y)
    "Oneway Cost (min)": ("Cost", "Minutes"),
    "Moves":             ("Moves", "Moves"),
    "Expanded":          ("Expanded Nodes", "Nodes"),
    "Runtime (ms)":      ("Runtime", "Milliseconds"),
}
FIGURES = [  # (sheet, tien to file, tieu de chung, cac metric)
    ("Uniform - Reachable", "uniform_reachable",
     "Uniform Cost, Reachable Goals", list(METRICS)),
    ("Non-uniform - Reachable", "nonuniform_reachable",
     "Non-uniform Cost, Reachable Goals", list(METRICS)),
    ("Uniform - Unreachable", "uniform_unreachable",
     "Uniform Cost, Unreachable Goals", ["Expanded", "Runtime (ms)"]),
    ("Non-uniform - Unreachable", "nonuniform_unreachable",
     "Non-uniform Cost, Unreachable Goals", ["Expanded", "Runtime (ms)"]),
]


def draw(ax, data, metric, title):
    for name, style in STYLES.items():
        rows = data[data["Algorithm"] == name]
        ax.plot(rows["Map size"], rows[metric], label=name, **style)
    short, unit = METRICS[metric]
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlabel("Map size")
    ax.set_ylabel(f"{unit} (log scale)")
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.grid(alpha=0.3)


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else "processed_exp1_results.xlsx"
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "charts2")
    out.mkdir(parents=True, exist_ok=True)

    for sheet, prefix, heading, metrics in FIGURES:
        data = pd.read_excel(source, sheet_name=sheet)

        # 1) Tung hinh rieng, de chen vao bao cao
        for metric in metrics:
            fig, ax = plt.subplots(figsize=(7, 4.8))
            draw(ax, data, metric, f"{METRICS[metric][0]}\n{heading}")
            ax.legend(handlelength=4)
            fig.tight_layout()
            slug = METRICS[metric][0].lower().replace(" ", "_").replace("-", "")
            fig.savefig(out / f"{prefix}_{slug}.png", dpi=200)
            plt.close(fig)

        # 2) Hinh tong hop cho moi tinh huong
        nrows = len(metrics) // 2
        fig, axes = plt.subplots(nrows, 2, figsize=(12, 4.4 * nrows + 1), squeeze=False)
        for ax, metric in zip(axes.flat, metrics):
            draw(ax, data, metric, METRICS[metric][0])
        fig.suptitle(heading, fontsize=15, fontweight="bold")
        handles, labels = axes[0][0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="lower center", ncol=5, handlelength=4)
        fig.tight_layout(rect=(0, 0.6 / (4.4 * nrows + 1), 1, 1))
        fig.savefig(out / f"overview_{prefix}.png", dpi=160)
        plt.close(fig)


if __name__ == "__main__":
    main()