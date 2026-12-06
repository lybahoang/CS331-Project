from UI import *
from algorithms.AStar import A_STAR_SEARCH
from include.Problem import *
from include.Result import *
import time

def handle_submit(map, selection):
    """ Creates the corresponding Problem instance and performs the chosen search"""
    initialState = State(selection.robotPosition[0], selection.robotPosition[1])
    goalState = State(selection.goalPosition[0], selection.goalPosition[1])
    problem = Problem(map, initialState, goalState)

    algorithms = {"A*": A_STAR_SEARCH}          # add the others as you write them
    algorithmName = selection.algorithm

    if algorithmName in algorithms:
        solution = []
        moves = []

        # Records the runtime of the algorithm
        startTime = time.perf_counter()
        node, expanded = algorithms[algorithmName](problem)
        endTime = time.perf_counter()
        elaspedTimeMS = (endTime - startTime) * 1000

        # Get the total cost, path, moves, and expanded state.
        totalCost = node.pathCost if node is not None else -math.inf
        while node is not None:
            solution.append(node.currentState)
            if node.action is not None: moves.append(node.action)
            node = node.parent
        solution.reverse()
        moves.reverse()

        UI.showPath(selection.robotPosition, moves)
        UI.showResults(
            Result(algorithmName,
                   totalCost,
                   [(s.row, s.col) for s in solution],
                   moves,
                   [(s.row, s.col) for s in expanded],
                   elaspedTimeMS)
        )

UI = UserInterface(on_submit=handle_submit)
UI.run()                    # blocks until the window is closed