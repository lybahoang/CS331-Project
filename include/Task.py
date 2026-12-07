"""
    Task class represents a task, which includes
        task name
        robots that can be assigned to the task
        slots that can be assigned to the task
        assigned robot
        assigned slot
"""
class Task:
    def __init__(self, name, pickupLocation):
        self.name = name
        self.pickupLocation = pickupLocation    # (row, col)