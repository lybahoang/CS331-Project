import math
# --------------------------------------------------------------------------
# Map class
# --------------------------------------------------------------------------
class Map:
    """Stores the confirmed grid map.

    Attributes
    ----------
    rows : int                          number of rows    (first coordinate)
    columns  : int                      number of columns (second coordinate)
    blockedCells    : list[(row, column)]
    robotPositions  : dict[robotNumber] -> (row, column)    e.g. {1: (0, 0), 2: (3, 2)}
    pickupPositions : dict[pickupTask]  -> (row, column)    e.g. {'A': (4, 4), 'B': (1, 3)}
    costs : dict[(row, column)] -> cost      every non-blocked cell. Cells that hold
                                      a robot or a goal always have cost 1;
                                      blank cells default to 1; numbered
                                      cells use the number entered.
    """

    def __init__(self, rows, columns, blockedCells, robotPositions,
                 pickupPositions, cellCosts=None):
        self.rows = rows
        self.columns = columns
        self.blockedCells = list(blockedCells)
        self.robotPositions = dict(robotPositions)
        self.pickupPositions = dict(pickupPositions)

        cellCosts = cellCosts or {}
        blocked = set(self.blockedCells)
        special = set(self.robotPositions.values()) | set(self.pickupPositions.values())

        self.costs = {}
        for row in range(rows):
            for col in range(columns):
                if (row, col) in blocked:
                    continue                      # robots cannot enter
                if (row, col) in special:
                    self.costs[(row, col)] = 1        # robot / goal cells cost 1
                else:
                    self.costs[(row, col)] = cellCosts.get((row, col), 1)

    # ---- member functions -------------------------------------------------
    def getRobotPosition(self, robot):
        """Returns (row, column) of the robot in the map."""
        if robot in self.robotPositions.keys():
            return self.robotPositions[robot]
        return None

    def getGoalPosition(self, goal):
        """Returns (row, column) of the goal (pickup locations)."""
        if goal in self.pickupPositions.keys():
            return self.pickupPositions[goal]
        return None

    def getCost(self, row, col):
        """Returns the cost at cell (row, col); math.inf for blocked or
        out-of-range cells."""
        return self.costs.get((row, col), math.inf)

    def getMinCost(self):
        """Returns the minimum cost per move in the map"""
        minCost = math.inf
        for cost in self.costs.values():
            if minCost > cost: minCost = cost
        return minCost

    def isBlocked(self, row, col):
        """Returns True if cell (row, col) is blocked, False otherwise."""
        return (row, col) in self.blockedCells

    def size(self):
        """Returns the size of the map as (row, column) = (rows, columns)."""
        return (self.rows, self.columns)

    def __repr__(self):
        return (f"Map(size={self.size()}, robots={self.robotPositions}, "
                f"goals={self.pickupPositions}, blocked={self.blockedCells})")

    def getRobotName(self, row, col):
        for robotNumber, (robotRow, robotCol) in self.robotPositions.items():
            if (row, col) == (robotRow, robotCol): return robotNumber
        return None

    def getGoalName(self, row, col):
        for taskName, (taskRow, taskCol) in self.pickupPositions.items():
            if (row, col) == (taskRow, taskCol):
                return taskName
        return None

    def __eq__(self, other):
        if not isinstance(other, Map):
            return NotImplemented
        return (
            self.rows == other.rows
            and self.columns == other.columns
            and self.blockedCells == other.blockedCells
            and self.robotPositions == other.robotPositions
            and self.pickupPositions == other.pickupPositions
            and self.costs == other.costs
        )
