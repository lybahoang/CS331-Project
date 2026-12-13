import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from map_io import *
from include.PathPlanner import *
from include.Result import *

from map_io import *

HERE = Path(__file__).resolve().parent   # experiments/
ROOT = HERE.parent                       # project root

def runTestCase(mapFile : str, outputFile : str):
    IMPLEMENTED_ALGORITHMS = {
        "BFS" : BFS,
        "DFS" : DFS,
        "UCS" : UCS,
        "Greedy" : GREEDY_BEST_FIRST_SEARCH,
        "A*" : A_STAR_SEARCH
    }
    map = load_map(mapFile)
    robots = map.robotPositions.keys()
    goals = map.pickupPositions.keys()
    pathPlanner = PathPlanner(map)
    with open(outputFile, "w", encoding="utf-8") as file:
        file.write("Robot,Goal,Algorithm,Path Found,Moves,Oneway Cost (min),Expanded,Runtime (ms)\n")
        for robot in robots:
            for goal in goals:
                for algorithm in IMPLEMENTED_ALGORITHMS:
                    result = pathPlanner.runSearch(algorithm, robot, goal)
                    file.write(
                        f"Robot {robot},{goal},{algorithm},"
                        f"{'Yes' if len(result.solution) > 0 else 'No'},"
                        f"{len(result.moves)},"
                        f"{result.onewayCost},"
                        f"{len(result.expanded)},"
                        f"{result.time_ms:.4f}\n"
                    )
                file.write("\n")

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

# Test case 7: uni_cost_10x10.json
runTestCase(
    mapFile=ROOT / "map_presets/uni_cost_50x50.json",
    outputFile=HERE / "uni_cost_map_50x50_results.csv"
)

# Test case 8: non_uni_cost_10x10.json
runTestCase(
    mapFile=ROOT / "map_presets/non_uni_cost_50x50.json",
    outputFile=HERE / "non_uni_cost_map_50x50_results.csv"
)