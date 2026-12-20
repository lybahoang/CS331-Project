import os
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent

CSV_FILE = ROOT / "exp2_results.csv"
OUTPUT_DIR = ROOT / "exp2_charts"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load and sort data
df = pd.read_csv(CSV_FILE)
df = df.sort_values(by="SNC")

# Normalise the Status column ("Feasible" / "Infeasible"); keep it as text.
df["Status"] = df["Status"].astype(str).str.strip().str.lower()

# Metrics to plot: (column, y-axis label, file name, symlog linear threshold of y-axis)
metrics = [
    ("Runtime (ms)", "Runtime (ms)", "runtime", 0.01),
    ("Calls", "Recursive Calls", "calls", 1),
    ("Backtracks", "Backtracks", "backtracks", 1),
]

styles = {
    "Backtracking": {"marker": "o", "linestyle": "-"},
    "Backtracking + MRV": {"marker": "s", "linestyle": "--"},
    "Backtracking + MRV + FC": {"marker": "^", "linestyle": "-."},
}

# The two kinds of instances: one graph for each of them, for every metric
cases = {
    "Feasible": df[df["Status"] == "feasible"],
    "Infeasible": df[df["Status"] == "infeasible"],
}


def plot_exp2():
    for case_name, case_df in cases.items():
        if case_df.empty:
            print(f"Warning: no {case_name.lower()} rows found in {CSV_FILE.name}")
            continue

        for col, ylabel, filename, ylinthresh in metrics:
            plt.figure(figsize=(10, 6))

            for method, group in case_df.groupby("Method"):
                group = group.sort_values(by="SNC")
                style = styles.get(method, {"marker": "o", "linestyle": "-"})

                plt.plot(
                    group["SNC"],
                    group[col],
                    label=method,
                    linewidth=2,
                    markersize=6,
                    **style,
                )

            plt.xscale("symlog", linthresh=100)
            plt.yscale("symlog", linthresh=ylinthresh)

            plt.title(
                f"{ylabel} vs. SNC ({case_name} Cases)",
                fontsize=14,
                fontweight="bold",
            )
            plt.xlabel("SNC (search space size after node consistency)", fontsize=12)
            plt.ylabel(ylabel, fontsize=12)
            plt.grid(True, which="both", linestyle=":", alpha=0.6)
            plt.legend(title="Method")
            plt.tight_layout()

            output_path = os.path.join(OUTPUT_DIR, f"{filename}_{case_name.lower()}.png")
            plt.savefig(output_path, dpi=300)
            plt.close()

    print("Done! Six graphs generated.")


if __name__ == "__main__":
    plot_exp2()