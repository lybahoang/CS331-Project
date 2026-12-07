""" 
    PathPlanner is responsible for computing paths from robot position(s)
    to pickup location(s)
"""
from include.Result import *
import time
from include.Problem import *
from include.State import *
from algorithms.AStar import *
from include.Robot import *

class PathPlanner:
    def runSearch(self, map, selection):
        """Runs one algorithm and packs the outcome into a Result object."""
        ALGORITHMS = {
            "A*" : A_STAR_SEARCH
        }

        # Create the problem
        robotRow, robotColumn = map.getRobotPosition(selection.robotNumber)   # Get row, col of robot
        initialState = State(robotRow, robotColumn)
        goalRow, goalColumn = map.getGoalPosition(selection.goalLetter)       # Get row, col of goal
        goalState = State(goalRow, goalColumn)
        problem = Problem(map, initialState, goalState)

        # Perform the search
        search = ALGORITHMS[selection.algorithm]
        t0 = time.perf_counter()
        outcome = search(problem)
        time_ms = (time.perf_counter() - t0) * 1000.0

        node, expanded = outcome
        expanded = [(s.row, s.col) for s in expanded]

        if node is None:                          # no solution
            return Result(selection.algorithm, None, [], [], expanded, time_ms)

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
            selection.algorithm,
            selection.robotNumber,
            selection.goalLetter,
            totalCost,
            solution,
            moves,
            expanded,
            time_ms)


    def computePaths(self, map):
        """
            Compute for each robot, its paths to goals, and returns a list of
            Robot objects.
        """
        robots = []
        for _, robot in map.robotPositions:    # for each robot
            reachableGoals = {}
            for _, goal in map.pickupLocations:    # for each goal
                result = self.runSearch("A*", map, robot, goal) # perform A*
                if result.cost is not None:
                    reachableGoals[goal] = result
            robots.append(
                Robot(map.getRobotName(robot[0], robot[1]), reachableGoals)
            )

        return robots
