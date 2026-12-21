import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # thư mục gốc của project

from include2.TaskScheduler import TaskScheduler
from include2.Constraint import *
from include1.PathPlanner import PathPlanner
from algorithms.Backtracking import *
from algorithms.BacktrackingMRV import *
from algorithms.BacktrackingMRVFC import *
from map_presets.map_io import load_map
import math


# IMPLEMENTED_ALGORITHMS = {
#     "Backtracking" : BACKTRACKING,
#     "Backtracking + MRV" : BACKTRACKING_MRV,
#     "Backtracking + MRV + FC" : BACKTRACKING_MRV_FC
# }

# # Test Case 1
# tasks = ['C', 'A', 'B', 'D']
# slots = {1: 16, 2: 12, 3: 16}
# robots = {1, 2}
# robotsAbilities = {
#     (1, 'A'): 16, (1, 'B'): 12, (1, 'C'): 8,  (1, 'D'): 16,
#     (2, 'A'): 8,  (2, 'B'): 4,  (2, 'C'): 8,  (2, 'D'): 8
# }

# constraints = [
#     SlotSpecificConstraint("A", {1}),   # Task A must be performed in Slot 1
#     BinaryConstraint("A", "B", completedBefore, COMPLETED_BEFORE),  # Task B is executed in a later slot than A
#     RobotSpecificConstraint("C", {2}),  # Task C must be executed by Robot 2
#     SlotSpecificConstraint("D", {1, 2}),    # Task D must be completed by the end of Slot 2
#     RobotEligibilityConstraint(slots, robotsAbilities), # Each robot must be capable of performing the task
#     *(
#         BinaryConstraint(task1, task2, noConflict, NO_CONFLICT)
#         for task1 in tasks
#         for task2 in tasks if task1 != task2
#     )
# ]

# csp = CSP(
#     variables=tasks,
#     domains={
#         'A': [(1, 1), (2, 1)],
#         'B': [(2, 1), (2, 2), (1, 1), (1, 3), (1, 2), (2, 3)],
#         'C': [(2, 2), (2, 1), (2, 3)],
#         'D': [(2, 2), (2, 1), (1, 1)] 
#     },
#     constraints=constraints
# )

# print("--- Test case 1 ---")
# for algorithmName, callable in IMPLEMENTED_ALGORITHMS.items():
#     start1 = time.perf_counter()
#     solution1, numBacktracks1, numRecursiveCalls1 = callable(csp)
#     end1 = time.perf_counter()
#     print("- Method:", algorithmName)
#     print("    Status:", "feasible" if solution1 else "infeasible")
#     print("    Solution:", solution1)
#     print("    Backtracks:", numBacktracks1)
#     print("    Recursive calls:", numRecursiveCalls1)
#     print(f"   Runtime (ms): {(end1 - start1) * 1000:.4f}")
#     print()



# # Test Case 2
# tasks = ['D', 'C', 'B', 'A']
# slots = {1: 60, 2: 45, 3: 30}
# robots = {1, 2}
# robotsAbilities = {
#     (1, 'A'): 22, (1, 'B'): 50, (1, 'C'): 28,  (1, 'D'): 34,
#     (2, 'A'): 46, (2, 'B'): 40, (2, 'C'): 16,  (2, 'D'): 14
# }

# constraints = [
#     RobotSpecificConstraint("B", {1}),   # Task B must be performed by Robot 1
#     BinaryConstraint("B", "C", completedBefore, COMPLETED_BEFORE),  # Task C is executed after Task B 
#     BinaryConstraint("C", "D", completedBefore, COMPLETED_BEFORE),  # Task D is executed after Task C
#     RobotSpecificConstraint("C", {2}),  # Task C must be executed by Robot 2
#     RobotEligibilityConstraint(slots, robotsAbilities), # Each robot must be capable of performing the task
#     *(
#         BinaryConstraint(task1, task2, noConflict, NO_CONFLICT)
#         for task1 in tasks
#         for task2 in tasks if task1 != task2
#     )
# ]

# csp2 = CSP(
#     variables=tasks,
#     domains={
#         'A': [(1, 2), (1, 3), (1, 1), (2, 1)],
#         'B': [(1, 1)],
#         'C': [(2, 2), (2, 3), (2, 1)],
#         'D': [(2, 1), (1, 2), (1, 1), (2, 2), (2, 3)] 
#     },
#     constraints=constraints
# )
# print("\n--- Test case 2 ---")
# for algorithmName, callable in IMPLEMENTED_ALGORITHMS.items():
#     start1 = time.perf_counter()
#     solution1, numBacktracks1, numRecursiveCalls1 = callable(csp2)
#     end1 = time.perf_counter()
#     print("- Method:", algorithmName)
#     print("    Status:", "feasible" if solution1 else "infeasible")
#     print("    Solution:", solution1)
#     print("    Backtracks:", numBacktracks1)
#     print("    Recursive calls:", numRecursiveCalls1)
#     print(f"   Runtime (ms): {(end1 - start1) * 1000:.4f}")
#     print()


# # Test Case 3
# tasks = ['D', 'C', 'B', 'A']
# slots = {1: 60, 2: 45, 3: 30}
# robots = {1, 2}
# robotsAbilities = {
#     (1, 'A'): 22, (1, 'B'): 50, (1, 'C'): 28,  (1, 'D'): 34,
#     (2, 'A'): 46, (2, 'B'): 40, (2, 'C'): 16,  (2, 'D'): 14
# }

# constraints = [
#     RobotSpecificConstraint("B", {1}),   # Task B must be performed by Robot 1
#     BinaryConstraint("B", "C", completedBefore, COMPLETED_BEFORE),  # Task C is executed after Task B 
#     BinaryConstraint("C", "D", completedBefore, COMPLETED_BEFORE),  # Task D is executed after Task C
#     RobotSpecificConstraint("C", {2}),  # Task C must be executed by Robot 2
#     RobotSpecificConstraint("D", {1}),  # Task D must be executed by Robot 1
#     RobotEligibilityConstraint(slots, robotsAbilities), # Each robot must be capable of performing the task
#     *(
#         BinaryConstraint(task1, task2, noConflict, NO_CONFLICT)
#         for task1 in tasks
#         for task2 in tasks if task1 != task2
#     )
# ]

# csp2 = CSP(
#     variables=tasks,
#     domains={
#         'A': [(1, 2), (1, 3), (1, 1), (2, 1)],
#         'B': [(1, 1)],
#         'C': [(2, 2), (2, 3), (2, 1)],
#         'D': [(1, 2), (1, 1)] 
#     },
#     constraints=constraints
# )
# print("\n--- Test case 3 ---")
# for algorithmName, callable in IMPLEMENTED_ALGORITHMS.items():
#     start1 = time.perf_counter()
#     solution1, numBacktracks1, numRecursiveCalls1 = callable(csp2)
#     end1 = time.perf_counter()
#     print("- Method:", algorithmName)
#     print("    Status:", "feasible" if solution1 else "infeasible")
#     print("    Solution:", solution1)
#     print("    Backtracks:", numBacktracks1)
#     print("    Recursive calls:", numRecursiveCalls1)
#     print(f"   Runtime (ms): {(end1 - start1) * 1000:.4f}")
#     print()



ROOT = Path(__file__).resolve().parents[2]
TEST_CASES = json.load(open(Path(__file__).resolve().parent / "exp2_test_cases.json"))
ALGOS = ["Backtracking", "Backtracking + MRV", "Backtracking + MRV + FC"]
REPS = 50                     # lặp để lấy runtime trung bình (calls/backtracks không đổi)

with open(Path(__file__).resolve().parent / "exp2_results.csv", "w", encoding="utf-8") as out:
    out.write("Test case,Method,Status,Calls,Backtracks,Runtime (ms),SNC\n")
    for name, test in TEST_CASES.items():
        map = load_map(ROOT / "map_presets" / "module2_test_cases_maps" / test["map_file"])
        abilities = PathPlanner(map).computePaths()          # round-trip from A*
        slots = {int(k): v for k, v in test["slots"].items()}
        unary = {"slot_specific":  {t: set(v) for t, v in test["slot_specific"].items()},
                 "robot_specific": {t: set(v) for t, v in test["robot_specific"].items()}}
        binary = {"before": [tuple(x) for x in test["before"]],
                  "same": [tuple(x) for x in test["same"]],
                  "before_or_same": [tuple(x) for x in test["before_or_same"]]}
        taskScheduler = TaskScheduler(
                            list(map.pickupPositions.keys()),
                            slots,
                            list(map.robotPositions.keys()),
                            abilities,
                            unary,
                            binary)
        
        snc = math.prod(
            len(domain)
            for domain in taskScheduler.csp.domains.values()
        )

        for algo in ALGOS:
            times = []
            for _ in range(REPS):
                result = taskScheduler.schedule(algo)
                times.append(result.runtime)

            out.write(f"{name},{algo},{'Feasible' if result.feasible else 'Infeasible'},"
                      f"{result.numRecursiveCalls},{result.numBacktracks},{sum(times)/len(times):.4f},"
                      f"{snc}\n")
print("Done -> experiment2/exp2_results.csv")