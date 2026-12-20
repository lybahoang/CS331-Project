"""
    The program helps extracts some test cases in exp1_results.csv
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import csv

def export_results(output_file: str, test_cases: list[tuple[str, str, str]],
                   input_file: str = "exp1_results.csv") -> None:
    selected_cases = set(test_cases)

    with open(Path(__file__).resolve().parent / input_file, "r", newline="", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)

        fieldnames = reader.fieldnames
        selected_rows = [
            row for row in reader
            if (row["Test case"], row["Robot"], row["Goal"]) in selected_cases
        ]

    with open(Path(__file__).resolve().parent / output_file, "w", newline="", encoding="utf-8") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(selected_rows)

    print(f"Exported {len(selected_rows)} rows to {output_file}")

def main():
    # non-uniform costs with reachable destinations
    export_results(
        "reachable_non_uni_costs.csv",
        [
            ("TC1_7x10_non_uniform_cost", "Robot 1", "A"),
            ("TC3_8x8_non_uniform_cost", "Robot 1", "B"),
            ("TC5_10x10_non_uniform_cost", "Robot 1", "C"),
            ("TC7_40x40_non_uniform_cost", "Robot 1", "A"),
            ("TC9_50x50_non_uniform_cost", "Robot 1", "A")
        ]
    )

    # uniform costs with reachable destinations
    export_results(
        "reachable_uni_costs.csv",
        [
            ("TC2_7x10_uniform_cost", "Robot 1", "A"),
            ("TC4_8x8_uniform_cost", "Robot 2", "B"),
            ("TC6_10x10_uniform_cost", "Robot 2", "A"),
            ("TC8_40x40_uniform_cost", "Robot 1", "B"),
            ("TC10_50x50_uniform_cost", "Robot 1", "A")
        ]
    )

    # non-uniform costs with reachable destinations
    export_results(
        "unreachable_non_uni_costs.csv",
        [
            ("TC1_7x10_non_uniform_cost", "Robot 1", "D"),
            ("TC3_8x8_non_uniform_cost", "Robot 1", "A"),
            ("TC5_10x10_non_uniform_cost", "Robot 1", "D"),
            ("TC7_40x40_non_uniform_cost", "Robot 2", "D"),
            ("TC9_50x50_non_uniform_cost", "Robot 2", "H")
        ]
    )

    # uniform costs with unreachable destinations
    export_results(
        "unreachable_uni_costs.csv",
        [
            ("TC2_7x10_uniform_cost", "Robot 1", "D"),
            ("TC4_8x8_uniform_cost", "Robot 1", "D"),
            ("TC6_10x10_uniform_cost", "Robot 1", "D"),
            ("TC8_40x40_uniform_cost", "Robot 1", "D"),
            ("TC10_50x50_uniform_cost", "Robot 4", "B")
        ]
    )


if __name__ == '__main__':
    main()