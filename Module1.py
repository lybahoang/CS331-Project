from UI import *
from include.PathPlanner import *

def createUI():
    """ 
        Create the User Interface and pass it a function to handle when
        user clicks on the Submit button
    """
    ui = None

    def on_submit1(map, selection):
        IMPLEMENTED_ALGORITHMS = {
            "A*"
        }

        algorithmName = selection.algorithm
        if algorithmName not in IMPLEMENTED_ALGORITHMS:
            messagebox.showinfo("Not available",
                                f"{algorithmName} has not been implemented yet.")
            return

        # Run the algorithm on the map and the user's choice
        result = PathPlanner().runSearch(
            algorithmName,  # algorithm name
            map,            # map
            selection.robotPosition,    # robot
            selection.goalPosition      # goal
        )
        ui.showResults(result)          # draws the path + fills Results panel

    ui = UserInterface(on_submit1=on_submit1)
    return ui


def main():
    createUI().run()


if __name__ == '__main__':
    main()