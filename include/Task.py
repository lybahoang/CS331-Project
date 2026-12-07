"""
    Task class represents a task, which includes
        task name
        robots that can be assigned to the task
        slots that can be assigned to the task
        assigned robot
        assigned slot
"""
class Task:
    def __init__(self, name, pickupLocation, possibleSlots, possibleRobots, assignedSlot=None, assignedRobot=None):
        self.name = name
        self.pickupLocation = pickupLocation
        self.possibleSlots = possibleSlots
        self.possibleRobots = possibleRobots
        self.assignedSlot = assignedSlot
        self.assignedRobot = assignedRobot