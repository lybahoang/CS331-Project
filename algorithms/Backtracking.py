import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include2.CSP import *
from include2.Type import *

def nodeConsistency(csp : CSP):
    for task in csp.domains:
        for constraint in csp.constraints:
            # find unary constraint on the task
            is_matching_unary = (
                isinstance(constraint, (SlotSpecificConstraint, RobotSpecificConstraint))
                and constraint.task == task
            )
            # get the robot eligibility constraint on the task
            is_eligibility = isinstance(constraint, RobotEligibilityConstraint)

            if is_matching_unary or is_eligibility:
                csp.domains[task] = [
                    value
                    for value in csp.domains[task]
                    if constraint.isSatisfied({task: value})
                ]

def isComplete(csp : CSP, assignment : Assignment):
    """ 
        Verify if an assignment is complete. Returns True if assignment is
        complete; otherwise False
    """
    for variable in csp.variables:
        if variable not in assignment.keys():
            return False
    return True


def isConsistent(csp : CSP, assignment : Assignment):
    """
        Verify if an assignment is consistent according to the constraints
        on variables in the csp.
        Returns True if assignment is consistent; otherwise returns False
    """
    for constraint in csp.constraints: 
        # verify only binary contraints because node consistency has been performed
        if (isinstance(constraint, BinaryConstraint)
            and constraint.isSatisfied(assignment) == False): return False
    return True


def chooseNextUnassignedVariable(csp : CSP, assignment : Assignment):
    """
        Return one unassigned variable in the csp. Return None if there
        are no unassgined variable.
    """
    for variable in csp.variables:
        if variable not in assignment.keys():
            return variable
    return None


# Backtracking algorithm without MRV, FC
def BACKTRACKING(csp : CSP, verbose : bool = False):
    return BACKTRACK(csp, {}, 0, 0, verbose)

def BACKTRACK(csp : CSP,
              assignment : Assignment,
              numBacktracks : int = 0,
              numRecursiveCalls : int = 0,
              verbose : bool = False):
    numRecursiveCalls += 1
    if verbose:
        print()
        print(f"*** {numRecursiveCalls}-th recursive call")
        print("- Current assignment:", assignment)

    # Base case
    if isComplete(csp, assignment): return assignment, numBacktracks, numRecursiveCalls

    # Recursive case
    nextVariable = chooseNextUnassignedVariable(csp, assignment)

    if verbose:
        print("- Next variable:", nextVariable)

    for value in csp.domains[nextVariable]:
        assignment[nextVariable] = value
        if verbose:
            print(f"   Try assigning: {nextVariable}: {value}")

        if isConsistent(csp, assignment):   # if the assignment of the next variable is consistent, explore it
            if verbose:
                print("   Chosen assignment: ", assignment)

            result, numBacktracks, numRecursiveCalls = BACKTRACK(
                csp, assignment, numBacktracks, numRecursiveCalls, verbose
            )

            if result is not None:
                return result, numBacktracks, numRecursiveCalls

            if verbose:
                print("   Backtracking:", nextVariable, value)

            del assignment[nextVariable]
            numBacktracks += 1

        else:   # if the assignment of the next variable is inconsistent, remove it
            if verbose:
                print("   Backtracking:", nextVariable, value)
            del assignment[nextVariable]
            numBacktracks += 1

    return None, numBacktracks, numRecursiveCalls



# slots = {1: 16, 2: 12, 3: 16}
# robots = {1, 2}
# tasks = {'A', 'B', 'C', 'D'}
# robotsAbilities = {
#     (1, 'A'): 10, (1, 'B'): 18, (1, 'C'): 9,  (1, 'D'): 30,
#     (2, 'A'): 8,  (2, 'B'): 12, (2, 'C'): 10, (2, 'D'): 10,
#     (3, 'A'): 5,  (3, 'B'): 40, (3, 'C'): 12, (3, 'D'): 8
# }
# constraints = {
#     SlotSpecificConstraint("A", {1}),
#     BinaryConstraint("A", "B", completedBefore, COMPLETED_BEFORE),
#     RobotSpecificConstraint("C", {2}),
#     SlotSpecificConstraint("D", {1, 2}),
#     RobotEligibilityConstraint(slots, robotsAbilities),
#     *(
#         BinaryConstraint(task1, task2, noConflict, NO_CONFLICT)
#         for task1 in tasks
#         for task2 in tasks if task1 != task2
#     )
# }
# csp = CSP(tasks, constraints, slots.keys(), robots)
# print(csp.variables)
# print(csp.domains)
# for c in csp.constraints:
#     print(c)
# start = time.perf_counter()
# solution, numBacktracks, numCalls = BACKTRACKING(csp, False)
# end = time.perf_counter()
# runtime = (end - start) * 1000
# print("Status: ", "feasible" if solution is not None else "infeasible")
# print("Solution: ", solution)
# print("Number of backtracks: ", numBacktracks)
# print("Number of recursive calls: ", numCalls)
# print("Runtime (ms):", runtime)