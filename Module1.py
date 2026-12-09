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


def on_submit1(map, selection):
    # print("--- Map")
    # print("Size:", self.map.size())
    # print("Robots:", self.map.robotPositions)
    # print("Goals:", self.map.pickupPositions)
    # print("Blocked:", self.map.blockedCells)
    # print("Costs: ", self.map.costs)
    # print("--- Selection:", self.selection)

    IMPLEMENTED_ALGORITHMS = {
        "A*"
    }

    if selection.algorithm not in IMPLEMENTED_ALGORITHMS:
        messagebox.showinfo(
            "Not available",
            f"{selection.algorithm} has not been implemented yet.")
        return

    # Run the algorithm on the map and the user's choice
    result : Result = PathPlanner(map).runSearch(
        selection.algorithm,     # algorithm
        selection.robotNumber,   # robot number
        selection.goalLetter,    # goal letter
        selection.details        # details of the search on cmd?
    )

    return result

def main():
    ui = UserInterface(on_submit1=on_submit1)
    ui.run()


if __name__ == '__main__':
    main()