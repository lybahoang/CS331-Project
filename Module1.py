from UI import *
from algorithms.AStar import A_STAR_SEARCH
from include.Problem import *
from include.Result import *
import time

# Algorithms
ALGORITHMS = {
    "A*" : A_STAR_SEARCH,
}


def runSearch(algorithmName, search, map, selection):
    """Runs one algorithm and packs the outcome into a Result object."""
    # Create the problem
    initialState = State(selection.robotPosition[0], selection.robotPosition[1])
    goalState = State(selection.goalPosition[0], selection.goalPosition[1])
    problem = Problem(map, initialState, goalState)

    # Perform the search
    t0 = time.perf_counter()
    outcome = search(problem)
    time_ms = (time.perf_counter() - t0) * 1000.0

    node, expanded = outcome
    expanded = [(s.row, s.col) for s in expanded]

    if node is None:                          # no solution
        return Result(algorithmName, None, [], [], expanded, time_ms)

    # Walk back from the goal node to the start to recover path and moves
    solution, moves = [], []
    totalCost = node.pathCost
    while node is not None:
        solution.append((node.currentState.row, node.currentState.col))
        if node.action is not None:
            moves.append(node.action)
        node = node.parent
    solution.reverse()
    moves.reverse()

    return Result(algorithmName, totalCost, solution, moves, expanded, time_ms)



def createUI():
    """ 
        Create the User Interface and pass it a function to handle when
        user clicks on the Submit button
    """
    ui = None

    def on_submit1(map, selection):
        algorithmName = selection.algorithm
        if algorithmName not in ALGORITHMS:
            messagebox.showinfo("Not available",
                                f"{algorithmName} has not been implemented yet.")
            return
        result = runSearch(algorithmName, ALGORITHMS[algorithmName], map, selection)
        ui.showResults(result)          # draws the path + fills Results panel

    ui = UserInterface(on_submit1=on_submit1)
    return ui


def main():
    createUI().run()


if __name__ == '__main__':
    main()