import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include1.Node import Node
from include1.Problem import *
from algorithms.HelperFunction import *


# Depth-first search
def DFS(problem : Problem, details : bool = False):
    """
        Depth-first search (graph search).
          - frontier is a LIFO stack: the deepest node is expanded first
          - late goal test: a node is tested when it is popped, not when generated
          - a reached set stores the states already expanded, so each state is
            expanded at most once and the search always terminates after at
            most rows*columns expansions (this also prevents cycles)

        Returns (goal node, expanded states), or (None, expanded states)
        if there is no solution.
    """
    node = Node(problem.initial)

    # A LIFO stack to store nodes
    frontier = [node]

    # A list to store states in the order the algorithm expanded them
    expanded = []

    # A set to store states that have been expanded
    reached = set()

    if details:
        print(f"--- frontier (stack, top on the right): {frontier}")

    while len(frontier) > 0:
        node = frontier.pop()                   # take the deepest node

        # Skip a state that was already expanded via another path
        if node.currentState in reached:
            continue
        reached.add(node.currentState)
        expanded.append(node.currentState)

        if details:
            print(f"Choose: {node.currentState}, depth-first, generating")

        # Late goal test
        if problem.isGoal(node.currentState): return node, expanded

        # Expanding the node
        for childNode in expand(problem, node):
            if childNode.currentState in reached:   # expanded before
                if details:
                    print(f"   * {childNode.action} - {childNode.currentState}: "
                          f"already expanded, skipped")
                continue
            if details:
                print(f"   * {childNode.action} - {childNode.currentState}: "
                      f"g(n) = {childNode.pathCost}")
            frontier.append(childNode)

        if details:
            print(f"\n--- frontier (stack, top on the right): {frontier}")

    return None, expanded   # no solution, but still report what was expanded
