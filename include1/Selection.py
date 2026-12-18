class Selection:
    def __init__(self, algorithm, robot, goal, details=False):
        self.algorithm = algorithm
        self.robotNumber = robot
        self.goalLetter = goal
        self.details = details

    def __repr__(self):
            return (f"Selection(algorithm={self.algorithm}, robot={self.robotNumber}, goal={self.goalLetter})")