class Selection:
    def __init__(self, algorithm, robot, goal, robotPosition, goalPosition):
        self.algorithm = algorithm
        self.robot = robot
        self.goal = goal
        self.robotPosition = robotPosition
        self.goalPosition = goalPosition

    def __repr__(self):
            return (f"Selection(algorithm={self.algorithm}, robot={self.robot}, "
                    f"goal={self.goal}, robotPosition={self.robotPosition}, goalPosition={self.goalPosition})")