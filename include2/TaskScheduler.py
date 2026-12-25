import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include2.Type import *
from include2.Constraint import *
from include2.CSP import *
from algorithms.Backtracking import *
from algorithms.BacktrackingMRV import *
from algorithms.BacktrackingMRVFC import *
from include2.SchedulingResult import *
import time, random
from itertools import combinations

SLOT_SPECIFIC = "slot_specific"
ROBOT_SPECIFIC = "robot_specific"
BEFORE = "before"
SAME = "same"
BEFORE_OR_SAME = "before_or_same"
DIFFERENT = "different"

class TaskScheduler:
    def __init__(self,
                 tasks  : list[TaskName],
                 slots  : dict[SlotNumber, SlotDuration],
                 robots : list[RobotNumber],
                 robotsAbilities : dict[tuple[RobotNumber, TaskName], float],
                 rawUnaryConstraints  : dict[str, dict[any, list]],
                 rawBinaryConstraints : dict[str, list[tuple[TaskName, TaskName]]]):
        self.tasks = tasks
        self.slots = slots
        self.robots = robots
        self.robotsAbilities = robotsAbilities
        self.rawUnaryConstraints = rawUnaryConstraints
        self.rawBinaryConstraints = rawBinaryConstraints
        self.csp = CSP(
            tasks,
            domains=self._buildInitialDomain(),
            constraints=self._buildConstraints())
        nodeConsistency(self.csp)


    def _buildUnaryConstraints(self):
        constraints : list[Constraint] = []

        for unaryConstraintType, constraint in self.rawUnaryConstraints.items():
            if unaryConstraintType == SLOT_SPECIFIC:    # Slot specific constraints
                for task, values in constraint.items():
                    constraints.append(
                        SlotSpecificConstraint(task, set(values))
                    )
            elif unaryConstraintType == ROBOT_SPECIFIC: # Robot specific constraints
                for task, values in constraint.items():
                    constraints.append(
                        RobotSpecificConstraint(task, set(values))
                    )

        # Robot eligibility constraints: duration(robot, task) <= duration(slot)
        for task in self.tasks:
            constraints.append(
                RobotEligibilityConstraint(task, self.slots, self.robotsAbilities)
            )

        return constraints

    def _buildBinaryConstraints(self):
        constraints: list[Constraint] = []

        for binaryConstraintType, scope in self.rawBinaryConstraints.items():
            if binaryConstraintType == BEFORE:  # Precendence: Before
                for task1, task2 in scope:
                    constraints.append(
                        BinaryConstraint(task1, task2, completedBefore, COMPLETED_BEFORE)
                    )
            elif binaryConstraintType == BEFORE_OR_SAME:    # Precedence: Before or Same
                for task1, task2 in scope:
                    constraints.append(
                        BinaryConstraint(task1, task2, completedBeforeOrSame, COMPLETED_BEFORE_OR_SAME)
                    )
            elif binaryConstraintType == SAME:  # Precedence: Same
                for task1, task2 in scope:
                    constraints.append(
                        BinaryConstraint(task1, task2, completedSame, COMPLETED_SAME)
                    )
            elif binaryConstraintType == DIFFERENT:
                for task1, task2 in scope:
                    constraints.append(
                        BinaryConstraint(task1, task2, different, COMPLETED_DIFFERENT)
                    )

        # No two robots on more than two tasks on the same time slot
        constraints.extend(
            BinaryConstraint(task1, task2, noConflict, NO_CONFLICT)
            for task1, task2 in combinations(self.tasks, 2)
        )

        return constraints

    def _buildConstraints(self) -> set[Constraint]:
        constraints : list[Constraint] = list(
            dict.fromkeys(self._buildUnaryConstraints() +
                          self._buildBinaryConstraints())
        )        

        return constraints

    def _buildInitialDomain(self) -> dict[Variable, list[DomainValue]]:
            domains = {}
    
            for task in self.tasks:
                domains[task] = [
                    (robot, slot)
                    for robot in self.robots
                    for slot in self.slots
                ]
    
            return domains

    
    def generate_new_csp_instance(self):
        random.shuffle(self.csp.variables)
        for _, domainValues in self.csp.domains.items():
            random.shuffle(domainValues)  # shuffle the domain for more scheduling results.


    def schedule(self, algorithm: str, details: bool = False) -> SchedulingResult:
        IMPLEMENTED_ALGORITHMS = {
            "Backtracking" : BACKTRACKING,
            "Backtracking + MRV" : BACKTRACKING_MRV,
            "Backtracking + MRV + FC" : BACKTRACKING_MRV_FC
        }

        # Call the chose scheduling algorithm and measure its runtime
        chosenSchedulingAlgorithm = IMPLEMENTED_ALGORITHMS.get(algorithm)
        if chosenSchedulingAlgorithm is None: return None
        start = time.perf_counter()
        solution, numBacktracks, numRecursiveCalls = chosenSchedulingAlgorithm(self.csp, details)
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