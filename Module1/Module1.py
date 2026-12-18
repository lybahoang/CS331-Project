import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from Module1.Module1UI import *
from include1.PathPlanner import *

class Module1Controller:
    def __init__(self):
        self.pathPlanner: PathPlanner = None
        self.lastConfig: Map = None

    def on_submit1(self, map: Map, selection: Selection) -> Result:
        currentConfig: Map = map

        # If pathPlanner is None or the map has been changed, rebuild the PathPlanner
        if self.pathPlanner is None or self.lastConfig != currentConfig:
            self.pathPlanner = self._build_path_planner(map)
            self.lastConfig = currentConfig

        # Print the map and selection on the terminal
        print("\n---------")
        self._print_path_planner_state()
        print(selection)
        print()

        # Run the algorithm on the map and the user's choice
        result : Result = self.pathPlanner.runSearch(
            selection.algorithm,     # algorithm
            selection.robotNumber,   # robot number
            selection.goalLetter,    # goal letter
            selection.details        # details of the search on cmd?
        )

        return result


    def _build_path_planner(self, map) -> PathPlanner:
        return PathPlanner(map)

    
    def _print_path_planner_state(self):
        print("Map")
        print("Size:", self.pathPlanner.map.size())
        print("Robots:", self.pathPlanner.map.robotPositions)
        print("Goals:", self.pathPlanner.map.pickupPositions)
        print("Blocked cells:", self.pathPlanner.map.blockedCells)
        print("Costs: ", self.pathPlanner.map.costs)
        

def main():
    controller = Module1Controller()
    ui = Module1UI(on_submit1=controller.on_submit1)
    ui.run()


if __name__ == '__main__':
    main()