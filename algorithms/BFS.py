import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include1.Node import Node
from include1.Problem import *
from algorithms.HelperFunction import *
from collections import deque

# Pseudocode (BFS with early goal test)
#
# function BFS(problem) returns a node or None
#     node <- Node(problem.initial)
#     if problem.IS-GOAL(node.currentState) then return node
#     frontier <- a FIFO queue with node in it
#     reached <- {node.currentState}
#     while frontier is not empty do
#         node <- POP(frontier)
#         for each childNode in EXPAND(problem, node) do
#             if problem.IS-GOAL(childNode.currentState) then return childNode
#             if childNode.currentState not in reached then
#                 add childNode.currentState to reached
#                 add childNode to frontier
#     return None


def BFS(problem : Problem, details : bool = False):
    node = Node(problem.initial)

    # A list to store states that have been expanded by the algorithm
    expanded = []

    # Check if the start is the goal
    if problem.isGoal(node.currentState):
        return node, expanded

    # FIFO
    frontier = deque([node])

    reached = {node.currentState}

    while len(frontier) > 0:
        node = frontier.popleft()
        expanded.append(node.currentState)

        if details:
            print(f"Choose: {node.currentState}, generating")

        # Expanding the node
        for childNode in expand(problem, node):
            state = childNode.currentState
            if details:
                print(f"   * {childNode.action} - {state}")

            # Check if the child is the goal (early goal test)
            if problem.isGoal(state):
                return childNode, expanded

            if state not in reached:
                reached.add(state)
                frontier.append(childNode)

        if details:
            print("--- frontier: ", end="")
            for n in frontier:
                print(n, end="   ")
            print()

    return None, expanded   # no path to the goal