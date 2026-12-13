from map_io import *
from include.PathPlanner import *
from include.Result import *

"maps/uni_cost_8x8.json"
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

# Test case 1: uni_cost_map_8x8.json
runTestCase(
    mapFile="maps/uni_cost_8x8.json",
    outputFile="experiments/uni_cost_map_8x8_results.csv"
)

# Test case 2: on unreachable_customize_8x8.json
runTestCase(
    mapFile="maps/non_uni_cost_8x8.json",
    outputFile="experiments/non_uni_cost_map_8x8_results.csv"
)
