"""Tong hop ket qua thi nghiem 1.

Cach chay:  python processData.py [exp1_results.csv] [processed_exp1_results.xlsx]
Can:        pip install pandas openpyxl
"""
import sys

import numpy as np
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill

ALGORITHMS = ["BFS", "DFS", "UCS", "Greedy", "A*"]
METRICS = ["Moves", "Oneway Cost (min)", "Expanded", "Runtime (ms)"]
SCENARIOS = [  # (ten sheet, loai chi phi, Path Found)
    ("Uniform - Reachable", "Uniform", "Yes"),
    ("Non-uniform - Reachable", "Non-uniform", "Yes"),
    ("Uniform - Unreachable", "Uniform", "No"),
    ("Non-uniform - Unreachable", "Non-uniform", "No"),
]


def load(path):
    df = pd.read_csv(path)
    # Ten test case co dang: TC1_7x10_non_uniform_cost
    parts = df["Test case"].str.extract(r"^TC\d+_(\d+)x(\d+)_(non_uniform|uniform)_cost$")
    if parts.isna().any().any():
        raise ValueError("Co ten test case khong dung dinh dang TCn_RxC_[non_]uniform_cost")
    df["rows"], df["cols"] = parts[0].astype(int), parts[1].astype(int)
    df["Map size"] = parts[0] + "x" + parts[1]
    df["Cost type"] = parts[2].map({"uniform": "Uniform", "non_uniform": "Non-uniform"})
    df["Algorithm"] = pd.Categorical(df["Algorithm"], ALGORITHMS, ordered=True)
    # Khong co duong di thi Moves va Cost khong co y nghia (file ghi 0 va inf)
    df.loc[df["Path Found"] == "No", ["Moves", "Oneway Cost (min)"]] = np.nan
    return df


def summarize(df, cost_type, found):
    part = df[(df["Cost type"] == cost_type) & (df["Path Found"] == found)]
    keys = ["rows", "cols", "Map size", "Algorithm"]
    table = part.groupby(keys, observed=True).agg(
        **{"Runs": ("Test case", "size")}, **{m: (m, "mean") for m in METRICS}
    )
    return table.reset_index().drop(columns=["rows", "cols"])


def style(ws):
    for row in ws.iter_rows():
        for cell in row:
            cell.font = Font(name="Arial", bold=cell.row == 1)
            cell.alignment = Alignment(horizontal="center")
            if cell.row == 1:
                cell.fill = PatternFill("solid", fgColor="D9E1F2")
            elif cell.column >= 4:
                cell.number_format = "0.0000" if cell.column == 7 else "0.00"
    for letter, width in zip("ABCDEFG", (12, 12, 8, 12, 20, 12, 15)):
        ws.column_dimensions[letter].width = width
    ws.freeze_panes = "A2"


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else "exp1_results.csv"
    target = sys.argv[2] if len(sys.argv) > 2 else "processed_exp1_results.xlsx"
    df = load(source)
    with pd.ExcelWriter(target, engine="openpyxl") as writer:
        for name, cost_type, found in SCENARIOS:
            table = summarize(df, cost_type, found)
            table.to_excel(writer, sheet_name=name, index=False, na_rep="N/A")
            style(writer.sheets[name])
            print(f"\n=== {name} ===")
            print(table.to_string(index=False, na_rep="N/A", float_format="{:.4f}".format))
    print(f"\nDa luu: {target}")


if __name__ == "__main__":
    main()