import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from abc import ABC, abstractmethod
from include2.Type import *
import math

COMPLETED_BEFORE = "completed before"
COMPLETED_SAME = "completed same time as"
COMPLETED_BEFORE_OR_SAME = "completed before or same time as"
NO_CONFLICT = "no conflict"

# An abstract base class for contraint
class Constraint(ABC):
    @abstractmethod
    def isSatisfied(self, assignment : Assignment) -> bool:
        """ Verify if an assignment is consistent in terms of a contraint"""
        pass


# An abtract base class for an unary constraint
class UnaryConstraint(Constraint):
    def __init__(self, task : TaskName):
        self.task = task    # The scope of the constraint

    @abstractmethod
    def isSatisfied(self, assignment : Assignment) -> bool:
        pass


# Slot specific constraint
class SlotSpecificConstraint(UnaryConstraint):
    def __init__(self,
                 task : TaskName,
                 allowedSlots : set[SlotNumber]):
        super().__init__(task)
        self.allowedSlots = allowedSlots

    def isSatisfied(self, assignment : Assignment) -> bool:
        if self.task not in assignment.keys():
            return True
        
        _, assignedSlot = assignment[self.task]
        return assignedSlot in self.allowedSlots

    def __repr__(self):
        return f"Unary constraint (slot specific): Task {self.task} : Slots {self.allowedSlots}"


# Robot specific constraint
class RobotSpecificConstraint(UnaryConstraint):
    def __init__(self,
                 task : TaskName,
                 allowedRobots : set[RobotNumber]):
        super().__init__(task)
        self.allowedRobots = allowedRobots

    def isSatisfied(self, assignment : Assignment) -> bool:
        if self.task not in assignment.keys():
            return True
        assignedRobot, _ = assignment[self.task]
        return assignedRobot in self.allowedRobots

    def __repr__(self):
        return f"Unary constraint (robot specific): Task {self.task} : Robots {self.allowedRobots}"


# class RobotEligibilityConstraint(UnaryConstraint):
#     def __init__(self,
#                  task,
#                  timeSlots : dict[SlotNumber, float],
#                  robotsAbilities : dict[tuple[RobotNumber, TaskName], float]):       
#         super().__init__(task)
#         self.timeSlots = timeSlots
#         self.robotsAbilities : dict[robotNumber, float] = {}
#         for (robotNumber, taskName), roundTripTime in robotsAbilities.items():
#             if taskName == self.task:
#                 self.robotsAbilities[robotNumber] = roundTripTime

#     def isSatisfied(self, assignment : Assignment) -> bool:
#         if self.task not in assignment.keys():
#             return True
#         assignedRobot, assignedSlot = assignment[self.task]
#         roundTripTime = self.robotsAbilities.get(assignedRobot)

#         if roundTripTime is None:   # Robot is not eligible for performing the task
#             return False
        
#         return roundTripTime <= self.timeSlots[assignedSlot]

# Robot eligibility constraint
class RobotEligibilityConstraint(Constraint):
    def __init__(self,
                 timeSlots : dict[SlotNumber, SlotDuration],
                 robotsAbilities : dict[tuple[RobotNumber, TaskName], float]):       
        self.timeSlots = timeSlots
        self.robotsAbilities = robotsAbilities

    def isSatisfied(self, assignment : Assignment) -> bool:
        for taskHasBeenAssigned in assignment.keys():
            assignedRobot, assignedSlot = assignment[taskHasBeenAssigned]
            roundTripTime = self.robotsAbilities.get((assignedRobot, taskHasBeenAssigned), math.inf)

            if roundTripTime == math.inf:   # Robot is not eligible for performing the task
                return False
        
            if roundTripTime > self.timeSlots[assignedSlot]:
                return False
        return True

    def __repr__(self):
            return f"Unary Constraint: RobotEligibility"


# Binary constraints
class BinaryConstraint(Constraint):
    def __init__(self,
                 task1 : TaskName,
                 task2 : TaskName,
                 condition,
                 relation : str):
            self.task1 = task1
            self.task2 = task2
            self.condition = condition
            self.relation = relation

    def isSatisfied(self, assignment : Assignment) -> bool:
        if (self.task1 not in assignment.keys() or
            self.task2 not in assignment.keys()): return True
        return self.condition(assignment[self.task1], assignment[self.task2])

    def __repr__(self):
        return f"Binary constraint: {self.task1} {self.relation} {self.task2}"
    

def completedBefore(assignedTask1 : DomainValue, assignedTask2 : DomainValue):
    _, assignedSlot1 = assignedTask1
    _, assignedSlot2 = assignedTask2
    return assignedSlot1 < assignedSlot2

def completedSame(assignedTask1 : DomainValue, assignedTask2 : DomainValue):
    _, assignedSlot1 = assignedTask1
    _, assignedSlot2 = assignedTask2
    return assignedSlot1 == assignedSlot2

def completedBeforeOrSame(assignedTask1 : DomainValue, assignedTask2 : DomainValue):
    _, assignedSlot1 = assignedTask1
    _, assignedSlot2 = assignedTask2
    return assignedSlot1 <= assignedSlot2

def noConflict(assignedTask1 : DomainValue, assignedTask2 : DomainValue):
    assignedRobot1, assignedSlot1 = assignedTask1
    assignedRobot2, assignedSlot2 = assignedTask2
    return (assignedRobot1 != assignedRobot2) or (assignedSlot1 != assignedSlot2)





def main():
    # Task A must be done in Slot 1 or Slot 2
    slotSpecificA = SlotSpecificConstraint('A', [1, 2])
    assignment : Assignment = {"A" : (3, 1)}
    print(f"Is (R3, S1) satisfied? {slotSpecificA.isSatisfied(assignment)}")
    print(slotSpecificA)

    # Task B must be done by Robot 3 or Robot 2
    assignment["B"] = (1, 1)
    robotSpecificB = RobotSpecificConstraint('B', [2, 3])
    print(f"Is (R1, S1) satisfied? {robotSpecificB.isSatisfied(assignment)}")
    print(robotSpecificB)

    # Task A must be completed before Task B
    A_before_B = BinaryConstraint("A", "B", completedBefore, COMPLETED_BEFORE)
    print(A_before_B)
    print(f"A: (R3, S1), B: (R1, S1). Satisfied? {A_before_B.isSatisfied(assignment)}")

    A_same_B = BinaryConstraint("A", "B", completedSame, COMPLETED_SAME)
    print(A_same_B)
    print(f"A: (R3, S1), B: (R1, S1). Satisfied? {A_same_B.isSatisfied(assignment)}")

    A_before_or_same_B = BinaryConstraint("A", "B", completedBeforeOrSame, COMPLETED_BEFORE_OR_SAME)
    print(A_before_or_same_B)
    print(f"A: (R3, S1), B: (R1, S1). Satisfied? {A_before_or_same_B.isSatisfied(assignment)}")

    constraint : list[Constraint] = [
        slotSpecificA,
        robotSpecificB,
        A_before_B,
        A_same_B,
        A_before_or_same_B
    ]

    for c in constraint:
        print(c)

if __name__ == '__main__':
    main()