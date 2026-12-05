from Problem import Problem
from Node import Node
import heapq

def expand(problem, node):
    """ Expanding a node and returning its children node"""
    childNode = []
    state = node.currentState

    for action in problem.actions(state):
        nextState = problem.result(state, action)
        cost = problem.actionCost(state, action, nextState) + node.pathCost
        childNode.append(Node(
            nextState, node, action, cost
        ))

    return childNode


# Heuristic function: h(n)
def heuristic_function(problem, currentState, goalState):
    minCost = problem.map.getMinCost()
    manhattanDistance = (
        abs(currentState.row - goalState.row) + abs(currentState.col - goalState.col))
    
    return minCost * manhattanDistance


# A Star search
def A_STAR_SEARCH(problem, heuristic=heuristic_function):
    node = Node(problem.initial)

    # A priority queue to store nodes
    frontier = [(node.pathCost + heuristic(problem, node.currentState, problem.goal), node)]

    # A reached list to store reached state together with its best-ever-known path
    best = {node.currentState : node}

    # A list to store state that has been expanded or visited by the algorithm
    expanded = []

    while len(frontier) > 0:
        _, node = heapq.heappop(frontier)
        expanded.append(node.currentState)

        # Check if the node is the goal
        if problem.isGoal(node.currentState): return node, expanded

        # Expanding the node
        for childNode in expand(problem, node):

            state = childNode.currentState
            if state not in best or childNode.pathCost < best[state].pathCost:
                heapq.heappush(
                    frontier,
                    (childNode.pathCost + heuristic(problem, state, problem.goal), childNode)
                )
                best[state] = childNode

    return None, expanded   # no solution, but still report what was expanded