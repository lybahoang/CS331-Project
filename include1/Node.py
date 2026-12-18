class Node:
    def __init__(self, state, parent=None, action=None, cost=0):
        self.currentState = state
        self.parent = parent
        self.action = action
        self.pathCost = cost

    def __lt__(self, other):
        return self.pathCost < other.pathCost

    def __repr__(self):
        return (f"({self.currentState.row}, {self.currentState.col})")