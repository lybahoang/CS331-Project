class Result:
    """Outcome of one search algorithm, as displayed by UserInterface.showResults().

    algorithm : str                 e.g. "A*"
    cost      : int | None          total cost of the solution
    solution  : list[(row, col)]    cells from start to goal ([] if none)
    moves     : list[str]           "UP" / "DOWN" / "LEFT" / "RIGHT"
    expanded  : list[(row, col)]    cells expanded, in order
    time_ms   : float               running time in milliseconds
    """

    def __init__(self, algorithm, cost, solution, moves, expanded, time_ms):
        self.algorithm = algorithm
        self.cost = cost
        self.solution = solution
        self.moves = moves
        self.expanded = expanded
        self.time_ms = time_ms

    def __repr__(self):
        return (f"Result({self.algorithm}, cost={self.cost}, "
                f"moves={len(self.moves)}, expanded={len(self.expanded)}, "
                f"time={self.time_ms:.3f} ms)")