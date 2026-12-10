from UI import *
from include.PathPlanner import *

# def createUI():
#     """ 
#         Create the User Interface and pass it a function to handle when
#         user clicks on the Submit button
#     """
#     ui = None

#     def on_submit1(map, selection):
#         IMPLEMENTED_ALGORITHMS = {
#             "A*"
#         }

#         if selection.algorithm not in IMPLEMENTED_ALGORITHMS:
#             messagebox.showinfo(
#                 "Not available",
#                 f"{selection.algorithm} has not been implemented yet.")
#             return

#         # Run the algorithm on the map and the user's choice
#         result = PathPlanner().runSearch(
#             map,        # map
#             selection.algorithm,     # algorithm
#             selection.robotNumber,   # robot number
#             selection.goalLetter    # goal letter 
#         )
#         ui.showResults(result)          # draws the path + fills Results panel

#     ui = UserInterface(on_submit1=on_submit1)
#     return ui


# def on_submit1(map, selection):
#     # print("--- Map")
#     # print("Size:", self.map.size())
#     # print("Robots:", self.map.robotPositions)
#     # print("Goals:", self.map.pickupPositions)
#     # print("Blocked:", self.map.blockedCells)
#     # print("Costs: ", self.map.costs)
#     # print("--- Selection:", self.selection)

#     # Run the algorithm on the map and the user's choice
#     result : Result = PathPlanner(map).runSearch(
#         selection.algorithm,     # algorithm
#         selection.robotNumber,   # robot number
#         selection.goalLetter,    # goal letter
#         selection.details        # details of the search on cmd?
#     )

#     return result

class Module1Controller:
    def __init__(self):
        self.pathPlanner : PathPlanner = None
        self.lastConfig = None

    def on_submit1(self, map, selection) -> Result:
        currentConfig = map
        # If pathPlanner is None or the map has been changed, rebuild the PathPlanner
        if self.pathPlanner is None or self.lastConfig != currentConfig:
            self.pathPlanner = self._build_path_planner(map)
            self.lastConfig = currentConfig

        # Print the map and selection on the terminal
        print("------")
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
        print("- Map")
        print("Size:", self.pathPlanner.map.size())
        print("Robots:", self.pathPlanner.map.robotPositions)
        print("Goals:", self.pathPlanner.map.pickupPositions)
        print("Blocked cells:", self.pathPlanner.map.blockedCells)
        print("Costs: ", self.pathPlanner.map.costs)
        

def main():
    controller = Module1Controller()
    ui = UserInterface(on_submit1=controller.on_submit1)
    ui.run()


if __name__ == '__main__':
    main()