import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from heapq import heappop, heappush
from itertools import count

from include1.Node import Node
from algorithms.AStar import heuristic_function
from algorithms.HelperFunction import expand


def GREEDY_BEST_FIRST_SEARCH(problem, heuristic=heuristic_function, details=False):
    """Return the goal node and the states removed from the frontier."""
    start = Node(problem.initial)
    order = count()
    start_priority = heuristic(problem, start.currentState, problem.goal)
    frontier = [(start_priority, next(order), start)]
    seen = {start.currentState}
    expanded = []

    while frontier:
        if details:
            print()
            print("Frontier:", [
                (queued.currentState, score)
                for score, _, queued in sorted(frontier)
            ])

        priority, _, node = heappop(frontier)
        expanded.append(node.currentState)

        if details:
            print(f"Choose {node.currentState}: h(n) = {priority}")

        if problem.isGoal(node.currentState):
            if details:
                print(f"Goal reached: path cost = {node.pathCost}")
            return node, expanded

        for child in expand(problem, node):
            state = child.currentState
            if state in seen:
                continue

            seen.add(state)
            priority = heuristic(problem, state, problem.goal)
            heappush(frontier, (priority, next(order), child))

            if details:
                print(f"  Queue {child.action} -> {state}: h(n) = {priority}")

    if details:
        print("No path found.")
    return None, expanded