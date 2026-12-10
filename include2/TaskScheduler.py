from include2.Type import *
from include2.Constraint import *
from include2.CSP import *
from algorithms.Backtracking import *
from include2.SchedulingResult import *
import time

SLOT_SPECIFIC = "slot_specific"
ROBOT_SPECIFIC = "robot_specific"
BEFORE = "before"
SAME = "same"
BEFORE_OR_SAME = "before_or_same"

class TaskScheduler:
    def __init__(self,
                 tasks  : set[TaskName],
                 slots  : dict[SlotNumber, SlotDuration],
                 robots : set[RobotNumber],
                 robotsAbilities : dict[tuple[RobotNumber, TaskName], float],
                 rawUnaryConstraints  : dict[str, dict[any, set]],
                 rawBinaryConstraints : dict[str, set[tuple[TaskName, TaskName]]],
                 details=False):
        self.tasks = tasks
        self.slots = slots
        self.robots = robots
        self.robotsAbilities = robotsAbilities
        self.rawUnaryConstraints = rawUnaryConstraints
        self.rawBinaryConstraints = rawBinaryConstraints
        self.csp = CSP(
            variables = tasks,
            constraints=self.__buildConstraints(),
            slots = set(self.slots.keys()),
            robots = self.robots)
        self.details = details


    def __buildConstraints(self) -> set[Constraint]:
        constraints : set[Constraint] = set()

        # Initiate UnaryConstraint objects
        for unaryConstraintType, constraint in self.rawUnaryConstraints.items():
            if unaryConstraintType == SLOT_SPECIFIC:    # Slot specific constraints
                for task, values in constraint.items():
                    constraints.add(
                        SlotSpecificConstraint(task, set(values))
                    )
            elif unaryConstraintType == ROBOT_SPECIFIC: # Robot specific constraints
                for task, values in constraint.items():
                    constraints.add(
                        RobotSpecificConstraint(task, set(values))
                    )

        # Robot eligibility constraints: duration(robot, task) <= duration(slot)
        constraints.add(
            RobotEligibilityConstraint(self.slots, self.robotsAbilities)
        )

        # Initiate BinaryConstraint objects
        for binaryConstraintType, scope in self.rawBinaryConstraints.items():
            if binaryConstraintType == BEFORE:  # Precendence: Before
                for task1, task2 in scope:
                    constraints.add(
                        BinaryConstraint(task1, task2, completedBefore, COMPLETED_BEFORE)
                    )
            elif binaryConstraintType == BEFORE_OR_SAME:    # Precedence: Before or Same
                for task1, task2 in scope:
                    constraints.add(
                        BinaryConstraint(task1, task2, completedBeforeOrSame, COMPLETED_BEFORE_OR_SAME)
                    )
            elif binaryConstraintType == SAME:  # Precedence: Same
                for task1, task2 in scope:
                    constraints.add(
                        BinaryConstraint(task1, task2, completedSame, COMPLETED_SAME)
                    )

        # No two robots on more than two tasks on the same time slot
        constraints.update(
            BinaryConstraint(task1, task2, noConflict, NO_CONFLICT)
            for task1 in self.tasks
            for task2 in self.tasks
            if task1 != task2
        )

        return constraints
    

    def schedule(self, algorithm : str) -> SchedulingResult:
        IMPLEMENTED_ALGORITHMS = {
            "Backtracking" : BACKTRACKING
        }

        # Call the chose scheduling algorithm and measure its runtime
        chosenSchedulingAlgorithm = IMPLEMENTED_ALGORITHMS.get(algorithm)
        if chosenSchedulingAlgorithm is None: return None
        start = time.perf_counter()
        solution, numBacktracks, numRecursiveCalls = chosenSchedulingAlgorithm(self.csp, self.details)
        end = time.perf_counter()

        # Return a SchedulingResult object
        if solution is not None:
            scheduling = {}
            for taskName, assignment in solution.items():
                robotNumber, slotNumber = assignment
                scheduling.setdefault(robotNumber, []).append((
                    taskName,
                    slotNumber,
                    self.slots[slotNumber],
                    self.robotsAbilities[(robotNumber, taskName)]
                ))
            schedulingResult = SchedulingResult(
                scheduling,
                numBacktracks,
                numRecursiveCalls,
                (end - start) * 1000,
                True
            )
        else:
            schedulingResult = SchedulingResult(
                {},
                numBacktracks,
                numRecursiveCalls,
                (end - start) * 1000,
                False
            )

        return schedulingResult