
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include1.Node import Node
from algorithms.HelperFunction import expand
import heapq


def UCS(problem, details=False):
    node = Node(problem.initial)

    # priority queue to store nodes
    frontier = [(node.pathCost, node)]

    # best path found for each state
    best = {node.currentState: node}

    # store states expanded by the algorithm
    expanded = []

    if details:
        for cost, node in list(frontier):
            print("--- frontier: ", end='')
            print(
                f"({node.currentState.row}, "
                f"{node.currentState.col}) - {cost}",
                end="   "
            )
        print()

    while len(frontier) > 0:

        # get node with the lowest path cost
        cost, node = heapq.heappop(frontier)

        # Skip outdated nodes.
        if cost > best[node.currentState].pathCost:
            continue
        expanded.append(node.currentState)

        # check if the node is the goal
        if problem.isGoal(node.currentState):
            return node, expanded

        if details:
            print(f"Choose: {node.currentState}, generating")

        # expand current node
        for childNode in expand(problem, node):
            state = childNode.currentState

            if details:
                print(
                    f"   * {childNode.action} - {state}: "
                    f"g(n) = {childNode.pathCost}"
                )

            if (
                state not in best
                or childNode.pathCost < best[state].pathCost
            ):
                heapq.heappush(
                    frontier,
                    (childNode.pathCost, childNode)
                )

                best[state] = childNode

        if details:
            print("\n--- frontier: ", end='')
            for cost, node in list(frontier):
                print(
                    f"({node.currentState.row}, "
                    f"{node.currentState.col}) - {cost}",
                    end="   "
                )
            print()

    return None, expanded