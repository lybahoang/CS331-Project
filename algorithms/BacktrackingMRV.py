import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include2.CSP import *
from include2.Type import *
from algorithms.Backtracking import *
import math

# Pseudocode (Backtracking with MRV)
#
# function BACKTRACKING-MRV(csp) returns an assignment or a failure
#     return BACKTRACK-MRV(csp, {})
#
# function BACKTRACK-MRV(csp, assignment) returns an assignment or a failure
#     # base case
#     if IS-COMPLETE(csp, assignment) then return assignment
#     # recursive case
#     nextVariable <- CHOOSE-NEXT-UNASSIGNED-VARIABLE-MRV(csp, assignment)
#     for each value in csp.DOMAINS(nextVariable) do:
#         add {nextVariable = value} to assignment
#         if IS-CONSISTENT(csp, assignment) then
#             result <- BACKTRACK-MRV(csp, assignment)
#             if result is not a failure then return result
#             remove {nextVariable = value} from assignment   # backtrack
#         else:
#             remove {nextVariable = value} from assignment   # backtrack
#     return failure
#
# function CHOOSE-NEXT-UNASSIGNED-VARIABLE-MRV(csp, assignment) return a variable or None
#     bestVariable <- None
#     bestCount <- ∞
#     bestDegree <- -1
#     for variable in csp.VARIABLES do:
#         if variable in assignment then continue
#         count <- COUNT-LEGAL-VALUES(csp, variable, assignment)
#         if count = 0 then return variable   # fail-first
#         degree <- DEGREE(csp, variable, assignment)
#         if count < bestCount or (count = bestCount and degree > bestDegree)
#         then   # tie-break by degree
#             bestVariable <- variable
#             bestCount <- count
#             bestDegree <- degree
#     return bestVariable
#
# function COUNT-LEGAL-VALUES(csp, variable, assignment) return an integer
#     count <- 0
#     for each value in csp.DOMAINS(variable) do:
#         add {variable = value} to assignment
#         if IS-CONSISTENT(csp, assignment) then count <- count + 1
#         remove {variable = value} from assignment
#     return count
#
# function DEGREE(csp, variable, assignment) return an integer
#     degree <- 0
#     for constraint in csp.CONSTRAINTS do:
#         if constraint is a binary constraint and variable is in its scope
#         then
#             other <- the other variable in the scope of constraint
#             if other not in assignment then degree <- degree + 1
#     return degree


def countLegalValues(csp : CSP, variable : Variable, assignment : Assignment):
    """
        Count the values in the domain of a variable that keep the
        assignment consistent.
    """
    count = 0
    for value in csp.domains[variable]:
        assignment[variable] = value
        if isConsistent(csp, assignment):
            count += 1
        del assignment[variable]
    return count


def degree(csp : CSP, variable : Variable, assignment : Assignment):
    """
        Count the binary constraints between a variable and the
        unassigned variables.
    """
    count = 0
    for constraint in csp.constraints:
        if isinstance(constraint, BinaryConstraint):
            if constraint.task1 == variable:
                other = constraint.task2
            elif constraint.task2 == variable:
                other = constraint.task1
            else:
                continue
            if other not in assignment.keys():
                count += 1
    return count


def chooseNextUnassignedVariableMRV(csp : CSP, assignment : Assignment):
    """
        Return the unassigned variable with the fewest legal values. Ties are
        broken by the highest degree. A variable with no legal values is
        returned right away. Return None if there are no unassigned variables.
    """
    bestVariable = None
    bestCount = math.inf
    bestDegree = -1
    for variable in csp.variables:
        if variable in assignment.keys():
            continue
        count = countLegalValues(csp, variable, assignment)
        if count == 0:   # fail-first
            return variable
        variableDegree = degree(csp, variable, assignment)
        if count < bestCount or (count == bestCount and variableDegree > bestDegree):   # tie-break by degree
            bestVariable = variable
            bestCount = count
            bestDegree = variableDegree
    return bestVariable


# Backtracking algorithm with MRV
def BACKTRACKING_MRV(csp : CSP, verbose : bool = False):
    return BACKTRACK_MRV(csp, {}, 0, 0, verbose)

def BACKTRACK_MRV(csp : CSP,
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
    nextVariable = chooseNextUnassignedVariableMRV(csp, assignment)

    if verbose:
        print("- Next variable:", nextVariable)

    for value in csp.domains[nextVariable]:
        assignment[nextVariable] = value
        if verbose:
            print(f"   Try assigning: {nextVariable}: {value}")

        if isConsistent(csp, assignment):   # if the assignment of the next variable is consistent, explore it
            if verbose:
                print("   Chosen assignment: ", assignment)

            result, numBacktracks, numRecursiveCalls = BACKTRACK_MRV(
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
