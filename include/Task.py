from include2.Type import *
"""
    Task class represents a task, which includes
        task name
        its position in the map
"""
class Task:
    def __init__(self, name : TaskName, pickupLocation):
        self.name = name
        self.pickupLocation = pickupLocation    # (row, col)