"""
Vẽ biểu đồ đường (line graph) cho Experiment 2 (CSP scheduling).

Trục x = SNC (kích thước không gian tìm kiếm sau node consistency).
Mỗi đường = 1 phương pháp: Backtracking, Backtracking + MRV, Backtracking + MRV + FC.
Mỗi chỉ số (Runtime, Calls, Backtracks) có 2 biểu đồ: Feasible và Infeasible.

File Excel đầu vào (exp2_summary.xlsx) cần có 2 trang tính "Feasible" và
"Infeasible", mỗi trang gồm các cột:
    Method, SNC, Calls, Backtracks, Runtime (ms)
Cần: pip install pandas openpyxl matplotlib

Cách dùng:
    python visualize.py                       # đọc exp2_summary.xlsx cạnh file này
    python visualize.py my_summary.xlsx --out exp2_charts --dpi 200
    python visualize.py exp2_summary.xlsx --linear     # tắt trục symlog

Kết quả trong <out>/ :
    exp2_all_metrics_feasible.png, exp2_all_metrics_infeasible.png   (tổng hợp 3 chỉ số: 2 biểu đồ trên, 1 biểu đồ dưới)
    backtracks_both.png, calls_both.png, runtime_both.png            (Feasible trên, Infeasible dưới, xếp dọc)
    runtime_feasible.png, calls_feasible.png, backtracks_feasible.png
    runtime_infeasible.png, calls_infeasible.png, backtracks_infeasible.png

Ghi chú:
  * Nếu có nhiều dòng cùng (Method, SNC) thì lấy trung bình để đường không bị
    zigzag; số lượng dòng được gộp không làm đổi các điểm duy nhất.
  * Backtracks có thể bằng 0 (ví dụ Forward Checking), nên dùng trục symlog
    (log không biểu diễn được 0).
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent

REQUIRED = {"Method", "SNC", "Calls", "Backtracks", "Runtime (ms)"}

# (cột, nhãn trục y, tên file, ngưỡng tuyến tính symlog của trục y)
METRICS = [
    ("Runtime (ms)", "Runtime (ms)", "runtime", 0.01),
    ("Calls", "Recursive calls", "calls", 1),
    ("Backtracks", "Backtracks", "backtracks", 1),
]
X_LINTHRESH = 100

METHODS = ["Backtracking", "Backtracking + MRV", "Backtracking + MRV + FC"]
COLORS = {"Backtracking": "#4C78A8", "Backtracking + MRV": "#F58518",
          "Backtracking + MRV + FC": "#54A24B"}
STYLES = {
    "Backtracking": {"marker": "o", "linestyle": "-"},
    "Backtracking + MRV": {"marker": "s", "linestyle": "--"},
    "Backtracking + MRV + FC": {"marker": "^", "linestyle": "-."},
}


def load(path: Path) -> pd.DataFrame:
    """Đọc 2 trang tính Feasible / Infeasible và gộp lại, thêm cột Status."""
    sheets = pd.read_excel(path, sheet_name=None)
    frames = []
    for name in ("Feasible", "Infeasible"):
        if name not in sheets:
            print(f"[!] {path.name} không có trang tính {name}")
            continue
        df = sheets[name]
        df.columns = [str(c).strip() for c in df.columns]
        missing = REQUIRED - set(df.columns)
        if missing:
            raise SystemExit(f"{path.name} [{name}]: thiếu cột {sorted(missing)}")
        df["Method"] = df["Method"].astype(str).str.strip()
        df["Status"] = name.lower()
        frames.append(df)
    if not frames:
        raise SystemExit(f"{path.name}: không có trang tính Feasible hay Infeasible")
    return pd.concat(frames, ignore_index=True)


def draw(ax, case_df, col, ylabel, ylinthresh, title, linear):
    # gộp các dòng trùng (Method, SNC) bằng trung bình, rồi sắp theo SNC
    agg = case_df.groupby(["Method", "SNC"], as_index=False)[col].mean()
    methods = [m for m in METHODS if m in set(agg["Method"])]
    methods += sorted(set(agg["Method"]) - set(METHODS))
    for method in methods:
        g = agg[agg["Method"] == method].sort_values("SNC")
        style = STYLES.get(method, {"marker": "o", "linestyle": "-"})
        ax.plot(g["SNC"], g[col], label=method, linewidth=2, markersize=6,
                color=COLORS.get(method), **style)
    if not linear:
        ax.set_xscale("symlog", linthresh=X_LINTHRESH)
        ax.set_yscale("symlog", linthresh=ylinthresh)
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlabel("SNC (search space size after node consistency)")
    ax.set_ylabel(ylabel + ("" if linear else " (symlog)"))
    ax.grid(True, which="both", linestyle=":", alpha=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def plot_exp2(xlsx_path: Path, out: Path, linear: bool, dpi: int):
    df = load(xlsx_path)
    out.mkdir(parents=True, exist_ok=True)
    cases = {"Feasible": df[df["Status"] == "feasible"],
             "Infeasible": df[df["Status"] == "infeasible"]}
    n_files = 0

    for case_name, case_df in cases.items():
        if case_df.empty:
            print(f"[!] Không có dòng {case_name.lower()} trong {xlsx_path.name}")
            continue
        tag = case_name.lower()

        # 1) mỗi chỉ số một file riêng
        for col, ylabel, filename, thr in METRICS:
            fig, ax = plt.subplots(figsize=(10, 6))
            draw(ax, case_df, col, ylabel, thr,
                 f"{ylabel} vs. SNC ({case_name} cases)", linear)
            ax.legend(title="Method")
            fig.tight_layout()
            fig.savefig(out / f"{filename}_{tag}.png", dpi=dpi)
            plt.close(fig)
            n_files += 1

        # 2) một file tổng hợp: 2 biểu đồ ở trên, 1 biểu đồ (căn giữa) ở dưới
        fig = plt.figure(figsize=(14, 11))
        gs = fig.add_gridspec(2, 4)
        axes = [fig.add_subplot(gs[0, 0:2]),
                fig.add_subplot(gs[0, 2:4]),
                fig.add_subplot(gs[1, 1:3])]
        for ax, (col, ylabel, _, thr) in zip(axes, METRICS):
            draw(ax, case_df, col, ylabel, thr, ylabel, linear)
        handles, names = axes[0].get_legend_handles_labels()
        fig.legend(handles, names, title="Method", ncol=3, loc="lower center", frameon=False)
        fig.suptitle(f"Experiment 2 — CSP methods ({case_name} cases)",
                     fontsize=14, fontweight="bold")
        fig.tight_layout(rect=(0, 0.06, 1, 0.96))
        fig.savefig(out / f"exp2_all_metrics_{tag}.png", dpi=dpi, bbox_inches="tight")
        plt.close(fig)
        n_files += 1

    # 3) mỗi chỉ số một figure có cả 2 trường hợp, xếp dọc: Feasible trên, Infeasible dưới
    if all(not c.empty for c in cases.values()):
        for col, ylabel, filename, thr in METRICS:
            fig, axes = plt.subplots(2, 1, figsize=(10, 11))
            for ax, (case_name, case_df) in zip(axes, cases.items()):
                draw(ax, case_df, col, ylabel, thr,
                     f"{ylabel} vs. SNC ({case_name} cases)", linear)
            handles, names = axes[0].get_legend_handles_labels()
            fig.legend(handles, names, title="Method", ncol=3,
                       loc="lower center", frameon=False)
            fig.suptitle(f"Experiment 2 — {ylabel}: Feasible vs. Infeasible",
                         fontsize=14, fontweight="bold")
            fig.tight_layout(rect=(0, 0.06, 1, 0.96))
            fig.savefig(out / f"{filename}_both.png", dpi=dpi, bbox_inches="tight")
            plt.close(fig)
            n_files += 1
    else:
        print("[!] Thiếu Feasible hoặc Infeasible, bỏ qua các biểu đồ *_both.png")

    print(f"Xong! Đã tạo {n_files} biểu đồ trong {out.resolve()}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xlsx", nargs="?", default=str(ROOT / "processed_exp2_results.xlsx"))
    ap.add_argument("--out", default=str(ROOT / "exp2_charts"))
    ap.add_argument("--linear", action="store_true", help="dùng trục tuyến tính")
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args()
    plot_exp2(Path(args.xlsx), Path(args.out), args.linear, args.dpi)


if __name__ == "__main__":
    main()