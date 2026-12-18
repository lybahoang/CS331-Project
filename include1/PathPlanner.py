""" 
    PathPlanner is responsible for computing paths from robot position(s)
    to pickup location(s)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

import time
from include1.Result import *
from include1.Problem import *
from include1.State import *
from include1.Robot import *
from include1.Map import *
from include2.Type import *
from algorithms.AStar import *
from algorithms.GreedyBFS import *
from algorithms.DFS import *
from algorithms.BFS import *
from algorithms.UCS import *

class PathPlanner:
    def __init__(self, map : Map):
        self.map = map
        
    def runSearch(self, algorithmName, robotNumber, goalLetter, details=False):
        """Runs one algorithm and packs the outcome into a Result object."""
        IMPLEMENTED_ALGORITHMS = {
            "A*" : A_STAR_SEARCH,
            "Greedy" : GREEDY_BEST_FIRST_SEARCH,
            "DFS" : DFS,
            "BFS" : BFS,
            "UCS" : UCS
        }

        # Create the problem
        robotRow, robotColumn = self.map.getRobotPosition(robotNumber)   # Get row, col of robot
        initialState = State(robotRow, robotColumn)
        goalRow, goalColumn = self.map.getGoalPosition(goalLetter)       # Get row, col of goal
        goalState = State(goalRow, goalColumn)
        problem = Problem(self.map, initialState, goalState)

        # Perform the search
        search = IMPLEMENTED_ALGORITHMS.get(algorithmName)
        if search is None: return None
        t0 = time.perf_counter()
        outcome = search(problem, details=details)
        time_ms = (time.perf_counter() - t0) * 1000.0

        node, expanded = outcome
        expanded = [(s.row, s.col) for s in expanded]

        if node is None:                          # no solution
            return Result(
                algorithmName,
                robotNumber,
                goalLetter,
                math.inf,
                [],
                [],
                expanded,
                time_ms)

        # Walk back from the goal node to the start to recover path and moves
        solution, moves = [], []
        totalCost = node.pathCost
        while node is not None:
            solution.append((node.currentState.row, node.currentState.col))
            if node.action is not None:
                moves.append(node.action)
            node = node.parent
        solution.reverse()
        moves.reverse()

        return Result(
            algorithmName,
            robotNumber,
            goalLetter,
            totalCost,
            solution,
            moves,
            expanded,
            time_ms)


    def computePaths(self):
        """
            Compute for each robot, its paths to goals, and returns a list of
            Robot objects.
        """
        results : dict[tuple[RobotNumber, TaskName], float] = {}

        for robotNumber in self.map.robotPositions.keys():       # for each robot
            for goalLetter in self.map.pickupPositions.keys():    # for each goal
                result = self.runSearch("A*", robotNumber, goalLetter) # perform A*
                if not math.isinf(result.onewayCost):
                    results[(robotNumber, goalLetter)] = result.onewayCost * 2

        return results
