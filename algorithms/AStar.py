import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include1.Node import Node
from algorithms.HelperFunction import *
import heapq

# Heuristic function: h(n)
def heuristic_function(problem, currentState, goalState):
    minCost = problem.map.getMinCost()
    manhattanDistance = (
        abs(currentState.row - goalState.row) + abs(currentState.col - goalState.col))
    
    return minCost * manhattanDistance


# A Star search
def A_STAR_SEARCH(problem, heuristic=heuristic_function, details=False):
    node = Node(problem.initial)

    # A priority queue to store nodes
    frontier = [(node.pathCost + heuristic(problem, node.currentState, problem.goal), node)]

    # A reached list to store reached state together with its best-ever-known path
    best = {node.currentState : node}

    # A list to store state that has been expanded or visited by the algorithm
    expanded = []

    if details:
        for fn, node in list(frontier):
            print("--- frontier: ", end='')
            print(f"({node.currentState.row}, {node.currentState.col}) - {fn}", end="   ")
        print()

    while len(frontier) > 0:
        _, node = heapq.heappop(frontier)

        # Skip oudated entries
        if node.pathCost > best[node.currentState].pathCost:
            continue
        expanded.append(node.currentState)

        if details:
            print(f"Choose: {node.currentState}, generating")

        # Check if the node is the goal
        if problem.isGoal(node.currentState):
            return node, expanded

        # Expanding the node
        for childNode in expand(problem, node):
            state = childNode.currentState
            if details:
                print(
                    f"   * {childNode.action} - {state}: "
                    f"f(n) = g(n) + h(n) = {childNode.pathCost} + {heuristic(problem, state, problem.goal)} = "
                    f"{childNode.pathCost + heuristic(problem, state, problem.goal)}")
                
            if state not in best or childNode.pathCost < best[state].pathCost:
                heapq.heappush(
                    frontier,
                    (childNode.pathCost + heuristic(problem, state, problem.goal), childNode)
                )
                best[state] = childNode

        if details:
            print("\n--- frontier: ", end='')
            for fn, node in list(frontier):
                print(f"({node.currentState.row}, {node.currentState.col}) - {fn}", end="   ")
            print()
    return None, expanded   # no solution, but still report what was expanded