from include2.Type import *
from include2.Constraint import *

class CSP:
    def __init__(self,
                 variables : list[Variable],
                 constraints : list[Constraint],
                 slots : list[SlotNumber],
                 robots : list[RobotNumber]):
        self.variables = variables
        self.constraints = constraints
        self.slots = slots
        self.robots = robots
        self.domains = self.buildInitialDomain()

    def buildInitialDomain(self) -> list[Variable, list[DomainValue]]:
        domains = {}

        for task in self.variables:
            domains[task] = [
                (robot, slot)
                for robot in self.robots
                for slot in self.slots
            ]

        return domains


# robots = [1, 2, 3]
# slots = [1, 2, 3, 4]
# tasks = ['A', 'B', 'C', 'D']
# constraints = [
#     SlotSpecificConstraint("A", [1]),
#     BinaryConstraint("A", "B", completedBefore, COMPLETED_BEFORE),
#     RobotSpecificConstraint("C", [2]),
#     SlotSpecificConstraint("D", [1, 2]),
# ]

# csp = CSP(tasks, constraints, slots, robots)
# print("Variables: ", csp.variables)
# for variable, values in csp.domains.items():
#     print(f"Domain of {variable}: ", values)
# for c in csp.constraints:
#     print(c)

# slotSpecific = {
#     TaskName : list[SlotNumber]
# }
"""
    for task, slots in slotSpecific.items():
        constraints.append[SlotSpecificConstraint(task, slots)]
"""
# robotSpecific = {
#   TaskName : list[RobotNumber]
# }
# timeSlots = dict[SlotNumber, SlotDuration]
# before = [
#     (TaskName, TaskName)
# ]
"""
    for task1, task2 in before:
        constraints.append[BinaryConstraint(task1, task2, completedBefore, COMPLETED_BEFORE)]

    results : dict[(RobotNumber, TaskName), float]

    constraints.append(RobotEligibilityConstraint(timeSlots, results))
"""

# dictionary of slot specific {T : []}
# dictionary of robot specific {T : []}
# list of before (<) [(T1, T2)]
# list of same (=) [(T1, T2)]
# list of before_or_same (<=) [(T1, T2)]