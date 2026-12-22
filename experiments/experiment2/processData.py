"""Tong hop ket qua thi nghiem 2.

Cach chay:  python summarize_exp2.py [exp2_results.csv] [processed_exp2_results.xlsx]
Can:        pip install pandas openpyxl
"""
import sys

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill

METHODS = ["Backtracking", "Backtracking + MRV", "Backtracking + MRV + FC"]
METRICS = ["SNC", "Calls", "Backtracks", "Runtime (ms)"]
STATUSES = ["Feasible", "Infeasible"]


def load(path):
    df = pd.read_csv(path)
    # Ten test case co dang: TC1 5x5 Feasible
    parts = df["Test case"].str.extract(r"^TC\d+ (\d+)x(\d+) (?:Feasible|Infeasible)$")
    if parts.isna().any().any():
        raise ValueError("Co ten test case khong dung dinh dang 'TCn RxC Feasible/Infeasible'")
    df["rows"], df["cols"] = parts[0].astype(int), parts[1].astype(int)
    df["Map size"] = parts[0] + "x" + parts[1]
    df["Method"] = pd.Categorical(df["Method"], METHODS, ordered=True)
    return df


def summarize(df, status):
    keys = ["rows", "cols", "Map size", "Method"]
    table = df[df["Status"] == status].groupby(keys, observed=True).agg(
        **{"Runs": ("Test case", "size")}, **{m: (m, "mean") for m in METRICS}
    )
    return table.reset_index().drop(columns=["rows", "cols"])


def style(ws):
    formats = {"SNC": "#,##0", "Calls": "0.00", "Backtracks": "0.00", "Runtime (ms)": "0.0000"}
    headers = [cell.value for cell in ws[1]]
    for row in ws.iter_rows():
        for cell in row:
            cell.font = Font(name="Arial", bold=cell.row == 1)
            cell.alignment = Alignment(horizontal="center")
            if cell.row == 1:
                cell.fill = PatternFill("solid", fgColor="D9E1F2")
            else:
                cell.number_format = formats.get(headers[cell.column - 1], "General")
    for letter, width in zip("ABCDEFG", (12, 27, 8, 20, 12, 14, 15)):
        ws.column_dimensions[letter].width = width
    ws.freeze_panes = "A2"


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else "exp2_results.csv"
    target = sys.argv[2] if len(sys.argv) > 2 else "processed_exp2_results.xlsx"
    df = load(source)
    with pd.ExcelWriter(target, engine="openpyxl") as writer:
        for status in STATUSES:
            table = summarize(df, status)
            table.to_excel(writer, sheet_name=status, index=False)
            style(writer.sheets[status])
            print(f"\n=== {status} ===")
            print(table.to_string(index=False))
    print(f"\nDa luu: {target}")


if __name__ == "__main__":
    main()