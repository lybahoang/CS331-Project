class Task:
    def __init__(self, name, possibleSlots, possibleRobots, assignedSlot=None, assignedRobot=None):
        self.name = name
        self.possibleSlots = possibleSlots
        self.possibleRobots = possibleRobots
        self.assignedSlot = assignedSlot
        self.assignedRobot = assignedRobot