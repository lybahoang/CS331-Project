import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include2.Type import *

class Result:
    """Outcome of one search algorithm, as displayed by UserInterface.showResults().

    algorithm : str                 e.g. "A*"
    oneWaycost  : int               oneway cost to the solution 
    robotNumber :                   the robot number performing the task
    goalLetter  :                   the pickup task name
    solution  : list[(row, col)]    cells from start to goal ([] if none)
    moves     : list[str]           "UP" / "DOWN" / "LEFT" / "RIGHT"
    expanded  : list[(row, col)]    cells expanded, in order
    time_ms   : float               running time in milliseconds
    """

    def __init__(self,
                 algorithm  : str,
                 whichRobot : RobotNumber,
                 whichGoal  : TaskName,
                 onewayCost : float,
                 solution   : list[tuple[int, int]],
                 moves      : list[str],
                 expanded   : list[tuple[int, int]],
                 time_ms    : float):
        self.algorithm = algorithm
        self.robotNumber = whichRobot
        self.goalLetter = whichGoal
        self.onewayCost = onewayCost
        self.solution = solution
        self.moves = moves
        self.expanded = expanded
        self.time_ms = time_ms

    def __repr__(self):
        return (f"Result({self.algorithm}, cost={self.onewayCost}, "
                f"Robot {self.robotNumber}, pickup location: {self.pickupLetter}"
                f"moves={len(self.moves)}, expanded={len(self.expanded)}, "
                f"time={self.time_ms:.3f} ms)")