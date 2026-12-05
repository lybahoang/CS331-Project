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
    robotPositions  : list[(row, column)]    index 0 = robot 1, index 1 = robot 2, ...
    pickupLocations : list[(row, column)]    index 0 = goal 'A', index 1 = 'B', ...
    costs : dict[(row, column)] -> cost      every non-blocked cell. Cells that hold
                                      a robot or a goal always have cost 1;
                                      blank cells default to 1; numbered
                                      cells use the number entered.
    """

    def __init__(self, rows, columns, blockedCells, robotPositions,
                 pickupLocations, cellCosts=None):
        self.rows = rows
        self.columns = columns
        self.blockedCells = list(blockedCells)
        self.robotPositions = list(robotPositions)
        self.pickupLocations = list(pickupLocations)

        cellCosts = cellCosts or {}
        blocked = set(self.blockedCells)
        special = set(self.robotPositions) | set(self.pickupLocations)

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
    def getBlockedCells(self):
        """Returns a list of blocked cells."""
        return list(self.blockedCells)

    def getRobotPositions(self):
        """Returns a list of positions of the robots in the map."""
        return list(self.robotPositions)

    def getGoals(self):
        """Returns a list of goals (pickup locations) in the map."""
        return list(self.pickupLocations)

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
                f"goals={self.pickupLocations}, blocked={self.blockedCells})")