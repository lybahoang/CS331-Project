import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from map_presets.map_io import *
from include1.PathPlanner import *
from include1.Result import *

from map_presets.map_io import *

# HERE = Path(__file__).resolve().parent   # experiments/
# ROOT = HERE.parent                       # project root
ROOT = Path(__file__).resolve().parents[2]
TEST_CASES = json.load(open(Path(__file__).resolve().parent / "exp1_test_cases.json"))
ALGOS = ["BFS", "DFS", "UCS", "Greedy", "A*"]
REPS = 10      # repeat measuring runtime 10 times and get the average


with open(Path(__file__).resolve().parent / "exp1_results.csv", "w", encoding="utf-8") as out:
    out.write("Test case,Robot,Goal,Algorithm,Path Found,Moves,Oneway Cost (min),Expanded,Runtime (ms)\n")
    for testCaseName, testCase in TEST_CASES.items():
        map = load_map(
            ROOT / "map_presets" / "module1_test_cases_maps" / testCase["map_file"])
        robots = map.robotPositions.keys()
        goals = map.pickupPositions.keys()
        pathPlanner = PathPlanner(map)
        for robot in robots:
            for goal in goals:
                for algorithm in ALGOS:
                    runtimes = []
                    for _ in range(REPS):   # record the runtime ten times
                        result = pathPlanner.runSearch(algorithm, robot, goal)
                        runtimes.append(result.time_ms)
                    out.write(
                        f"{testCaseName},Robot {robot},{goal},{algorithm},"
                        f"{'Yes' if len(result.solution) > 0 else 'No'},"
                        f"{len(result.moves)},"
                        f"{result.onewayCost},"
                        f"{len(result.expanded)},"
                        f"{sum(runtimes)/len(runtimes):.4f}\n"
                    )
print("Done -> experiment1/exp1_results.csv")



# def runTestCase(mapFile : str, outputFile : str):
#     IMPLEMENTED_ALGORITHMS = {
#         "BFS" : BFS,
#         "DFS" : DFS,
#         "UCS" : UCS,
#         "Greedy" : GREEDY_BEST_FIRST_SEARCH,
#         "A*" : A_STAR_SEARCH
#     }
#     map = load_map(mapFile)
#     robots = map.robotPositions.keys()
#     goals = map.pickupPositions.keys()
#     pathPlanner = PathPlanner(map)
#     with open(outputFile, "w", encoding="utf-8") as file:
#         file.write("Robot,Goal,Algorithm,Path Found,Moves,Oneway Cost (min),Expanded,Runtime (ms)\n")
#         for robot in robots:
#             for goal in goals:
#                 for algorithm in IMPLEMENTED_ALGORITHMS:
#                     result = pathPlanner.runSearch(algorithm, robot, goal)
#                     file.write(
#                         f"Robot {robot},{goal},{algorithm},"
#                         f"{'Yes' if len(result.solution) > 0 else 'No'},"
#                         f"{len(result.moves)},"
#                         f"{result.onewayCost},"
#                         f"{len(result.expanded)},"
#                         f"{result.time_ms:.4f}\n"
#                     )
#                 file.write("\n")

# # Test case 1: uni_cost_map_8x8.json
# runTestCase(
#     mapFile=ROOT / "map_presets/uni_cost_8x8.json",
#     outputFile=HERE / "uni_cost_map_8x8_results.csv"
# )

# # Test case 2: on unreachable_customize_8x8.json
# runTestCase(
#     mapFile=ROOT / "map_presets/non_uni_cost_8x8.json",
#     outputFile=HERE / "non_uni_cost_map_8x8_results.csv"
# )
  
# # Test case 3: uni_cost_7x10.json (goal D unreachable)
# runTestCase(
#     mapFile=ROOT / "map_presets/uni_cost_7x10.json",
#     outputFile=HERE / "uni_cost_map_7x10_results.csv"
# )

# # Test case 4: non_uni_cost_7x10.json (goal D unreachable)
# runTestCase(
#     mapFile=ROOT / "map_presets/non_uni_cost_7x10.json",
#     outputFile=HERE / "non_uni_cost_map_7x10_results.csv"
# )

# # Test case 5: uni_cost_10x10.json
# runTestCase(
#     mapFile=ROOT / "map_presets/uni_cost_10x10.json",
#     outputFile=HERE / "uni_cost_map_10x10_results.csv"
# )

# # Test case 6: non_uni_cost_10x10.json
# runTestCase(
#     mapFile=ROOT / "map_presets/non_uni_cost_10x10.json",
#     outputFile=HERE / "non_uni_cost_map_10x10_results.csv"
# )

# # Test case 7: uni_cost_10x10.json
# runTestCase(
#     mapFile=ROOT / "map_presets/uni_cost_50x50.json",
#     outputFile=HERE / "uni_cost_map_50x50_results.csv"
# )

# # Test case 8: non_uni_cost_10x10.json
# runTestCase(
#     mapFile=ROOT / "map_presets/non_uni_cost_50x50.json",
#     outputFile=HERE / "non_uni_cost_map_50x50_results.csv"
# )