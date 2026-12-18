import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include1.Map import *
from include1.State import *
LEFT = "LEFT"
RIGHT = "RIGHT"
UP = "UP"
DOWN = "DOWN"

class Problem:
    def __init__(self, map, initial, goal):
        self.map = map  # A Map object
        self.initial = initial  # A State object
        self.goal = goal    # A State object


    def actions(self, state):
        validActions = []

        # Check if GO LEFT is possible
        if (state.col - 1 >= 0
            and not self.map.isBlocked(state.row, state.col - 1)):
            validActions.append(LEFT)

        # Check if GO RIGHT is possible
        if (state.col + 1 <= self.map.columns - 1
            and not self.map.isBlocked(state.row, state.col + 1)):
            validActions.append(RIGHT)

        # Check if GO UP is possible
        if state.row - 1 >= 0 and not self.map.isBlocked(state.row - 1, state.col):
            validActions.append(UP)

        # Check if GO DOWN is possible
        if state.row + 1 <= self.map.rows - 1 and not self.map.isBlocked(state.row + 1, state.col):
            validActions.append(DOWN)

        return validActions


    def isGoal(self, state):
        return state == self.goal


    def actionCost(self, currentState, action, nextState):
        if action not in self.actions(currentState):    # If action is not valid
            return None
        return self.map.getCost(nextState.row, nextState.col)


    def result(self, state, action):
        if action not in self.actions(state):   # If action is not value
            return None
        if action == LEFT:
            return State(state.row, state.col - 1)
        if action == RIGHT:
            return State(state.row, state.col + 1)
        if action == UP:
            return State(state.row - 1, state.col)
        if action == DOWN:
            return State(state.row + 1, state.col)