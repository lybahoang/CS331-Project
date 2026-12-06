from include.Node import *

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