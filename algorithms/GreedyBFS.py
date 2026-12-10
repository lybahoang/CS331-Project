from heapq import heappop, heappush
from itertools import count

from algorithms.HelperFunction import expand
from include.Node import Node
from algorithms.AStar import heuristic_function


# def manhattan_distance(state, goal):
#     return abs(state.row - goal.row) + abs(state.col - goal.col)


def GREEDY_BEST_FIRST_SEARCH(problem, details=False):
    start = Node(problem.initial)
    order = count()
    frontier = [
        (heuristic_function(problem, start.currentState, problem.goal), next(order), start)
    ]
    seen = {start.currentState}
    expanded = []

    # if details:
    #     for hn, node in list(frontier):
    #         print("--- frontier: ", end='')
    #         print(f"({node.currentState.row}, {node.currentState.col}) - {hn}", end="   ")

    while frontier:
        _, _, node = heappop(frontier)
        expanded.append(node.currentState)

        # if details:
        #     print(f"Choose: {node.currentState}, generating")

        if problem.isGoal(node.currentState):
            return node, expanded

        for child in expand(problem, node):
            state = child.currentState

            # if details:
            #     print(
            #         f"   * {child.action} - {state}: "
            #         f"f(n) = g(n) + h(n) = {heuristic_function(problem, state, problem.goal)} = "
            #         f"{heuristic_function(problem, state, problem.goal)}")
                            
            if state in seen:
                continue

            seen.add(state)
            priority = heuristic_function(problem, state, problem.goal)
            heappush(frontier, (priority, next(order), child))

        # if details:
        #     print("\n--- frontier: ", end='')
        #     for fn, node in list(frontier):
        #         print(f"({node.currentState.row}, {node.currentState.col}) - {fn}", end="   ")
        #     print()
    return None, expanded
