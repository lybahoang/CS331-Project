import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include.Node import Node
from algorithms.HelperFunction import *
from include.Problem import *


def is_cycle(node):
    """Ancestor path check: returns True if node's state already appears
    on the path from its parent back to the root (i.e. a cycle)."""
    state = node.currentState
    ancestor = node.parent
    while ancestor is not None:
        if ancestor.currentState == state:
            return True
        ancestor = ancestor.parent
    return False


# Depth-first search
def DFS(problem : Problem, details : bool = False, useReached : bool = True):
    """
        Depth-first search.
          - frontier is a LIFO stack: the deepest node is expanded first
          - late goal test: a node is tested when it is popped, not when generated
          - useReached=False (tree-like search, as in the lecture notes, not used by the app):
            cycles are detected by checking the node's ancestors only.
            Memory is small, but when the goal is unreachable it enumerates
            every simple path, which is exponential (hangs even on a 6x6 grid).
          - useReached=True (graph search, the default used by the app): a state is never expanded twice,
            so the search always terminates after at most rows*columns expansions.

        Returns (goal node, expanded states), or (None, expanded states)
        if there is no solution.
    """
    node = Node(problem.initial)

    # A LIFO stack to store nodes
    frontier = [node]

    # A list to store states in the order the algorithm expanded them
    expanded = []

    # States already expanded (only used when useReached=True)
    reached = set()

    if details:
        print(f"--- frontier (stack, top on the right): {frontier}")

    while len(frontier) > 0:
        node = frontier.pop()                   # take the deepest node
        if useReached:
            if node.currentState in reached:    # already expanded via another path
                continue
            reached.add(node.currentState)
        expanded.append(node.currentState)

        if details:
            print(f"Choose: {node.currentState}, depth-first, generating")

        # Late goal test
        if problem.isGoal(node.currentState): return node, expanded

        # Expanding the node
        for childNode in expand(problem, node):
            if useReached:
                skip = childNode.currentState in reached    # expanded before
            else:
                skip = is_cycle(childNode)                  # on its own path
            if skip:
                if details:
                    print(f"   * {childNode.action} - {childNode.currentState}: "
                          f"{'already expanded' if useReached else 'cycle'}, skipped")
                continue
            if details:
                print(f"   * {childNode.action} - {childNode.currentState}: "
                      f"g(n) = {childNode.pathCost}")
            frontier.append(childNode)

        if details:
            print(f"\n--- frontier (stack, top on the right): {frontier}")

    return None, expanded   # no solution, but still report what was expanded
