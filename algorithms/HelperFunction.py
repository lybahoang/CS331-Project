import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include1.Node import *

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