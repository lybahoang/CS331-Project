import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

import math
from include2.CSP import *
from include2.Type import *
from algorithms.Backtracking import isComplete, isConsistent
from algorithms.BacktrackingMRV import degree

# Pseudocode (Backtracking with MRV and Forward Checking)
#
# function BACKTRACKING-MRV-FC(csp) returns an assignment or a failure
#     domains <- copy of csp.DOMAINS
#     neighborConstraints <- map each variable to its binary-constrained neighbors
#     return BACKTRACK-MRV-FC(csp, {}, domains, neighborConstraints)
#
# function BACKTRACK-MRV-FC(csp, assignment, domains, neighborConstraints) returns an assignment or a failure
#     if IS-COMPLETE(csp, assignment) then return assignment
#     nextVariable <- CHOOSE-NEXT-UNASSIGNED-VARIABLE-MRV-FC(csp, assignment, domains)
#     for each value in domains[nextVariable] do:
#         add {nextVariable = value} to assignment
#         if IS-CONSISTENT(csp, assignment) then
#             fcOk, savedDomains <- FORWARD-CHECK(nextVariable, value, assignment, domains, neighborConstraints)
#             if fcOk then
#                 result <- BACKTRACK-MRV-FC(csp, assignment, domains, neighborConstraints)
#                 if result is not a failure then return result
#             RESTORE-DOMAINS(domains, savedDomains)
#         remove {nextVariable = value} from assignment   # backtrack
#     return failure


def buildNeighborConstraints(csp: CSP) -> dict[Variable, dict[Variable, list[BinaryConstraint]]]:
    """
        Map each variable to its binary-constrained neighbors and all
        BinaryConstraint objects shared between them.
    """
    neighborConstraints: dict[Variable, dict[Variable, list[BinaryConstraint]]] = {
        var: {} for var in csp.variables
    }
    for constraint in csp.constraints:
        if isinstance(constraint, BinaryConstraint):
            t1, t2 = constraint.task1, constraint.task2
            if t1 == t2:
                continue
            neighborConstraints.setdefault(t1, {}).setdefault(t2, []).append(constraint)
            neighborConstraints.setdefault(t2, {}).setdefault(t1, []).append(constraint)
    return neighborConstraints


def chooseNextUnassignedVariableMRVFC(csp: CSP,
                                     assignment: Assignment,
                                     domains: dict[Variable, list[DomainValue]]):
    """
        Return the unassigned variable with the fewest remaining values in its
        pruned domain (MRV). Ties are broken by highest degree among unassigned
        neighbors. A variable with an empty domain is returned right away.
    """
    bestVariable = None
    bestCount = math.inf
    bestDegree = -1

    for variable in csp.variables:
        if variable in assignment:
            continue

        count = len(domains[variable])
        if count == 0:   # fail-first
            return variable

        variableDegree = degree(csp, variable, assignment)
        if count < bestCount or (count == bestCount and variableDegree > bestDegree):
            bestVariable = variable
            bestCount = count
            bestDegree = variableDegree

    return bestVariable


def forwardCheck(variable: Variable,
                 value: DomainValue,
                 assignment: Assignment,
                 domains: dict[Variable, list[DomainValue]],
                 neighborConstraints: dict[Variable, dict[Variable, list[BinaryConstraint]]],
                 verbose: bool = False):
    """
        Prune values from domains of unassigned neighbors that conflict with
        {variable: value}. Returns (True, savedDomains) if all neighbor domains
        remain non-empty; otherwise (False, savedDomains) on a domain wipeout.
    """
    savedDomains: dict[Variable, list[DomainValue]] = {}

    for neighbor, constraints in neighborConstraints.get(variable, {}).items():
        if neighbor in assignment:
            continue

        kept: list[DomainValue] = []
        pruned: list[DomainValue] = []

        for neighborValue in domains[neighbor]:
            pairAssignment = {variable: value, neighbor: neighborValue}
            if all(c.isSatisfied(pairAssignment) for c in constraints):
                kept.append(neighborValue)
            else:
                pruned.append(neighborValue)

        if pruned:
            savedDomains[neighbor] = domains[neighbor]
            domains[neighbor] = kept
            if verbose:
                print(f"   FC pruned from {neighbor}: {pruned} -> remaining: {kept}")
            if len(kept) == 0:
                if verbose:
                    print(f"   FC domain wipeout on {neighbor}")
                return False, savedDomains

    return True, savedDomains


def restoreDomains(domains: dict[Variable, list[DomainValue]],
                   savedDomains: dict[Variable, list[DomainValue]]):
    """
        Restore domains that were pruned during forward checking.
    """
    for variable, oldDomain in savedDomains.items():
        domains[variable] = oldDomain


# Backtracking algorithm with MRV and Forward Checking
def BACKTRACKING_MRV_FC(csp: CSP, verbose: bool = False):
    domains = {var: list(csp.domains[var]) for var in csp.variables}
    neighborConstraints = buildNeighborConstraints(csp)
    return BACKTRACK_MRV_FC(csp, {}, domains, neighborConstraints, 0, 0, verbose)


def BACKTRACK_MRV_FC(csp: CSP,
                     assignment: Assignment,
                     domains: dict[Variable, list[DomainValue]],
                     neighborConstraints: dict[Variable, dict[Variable, list[BinaryConstraint]]],
                     numBacktracks: int = 0,
                     numRecursiveCalls: int = 0,
                     verbose: bool = False):
    numRecursiveCalls += 1
    if verbose:
        print()
        print(f"*** {numRecursiveCalls}-th recursive call")
        print("- Current assignment:", assignment)

    # Base case
    if isComplete(csp, assignment):
        return assignment, numBacktracks, numRecursiveCalls

    # Recursive case
    nextVariable = chooseNextUnassignedVariableMRVFC(csp, assignment, domains)

    if verbose:
        print("- Next variable:", nextVariable)

    for value in list(domains[nextVariable]):
        assignment[nextVariable] = value
        if verbose:
            print(f"   Try assigning: {nextVariable}: {value}")

        if isConsistent(csp, assignment):
            if verbose:
                print("   Chosen assignment: ", assignment)

            fcOk, savedDomains = forwardCheck(
                nextVariable, value, assignment, domains, neighborConstraints, verbose
            )

            if fcOk:
                result, numBacktracks, numRecursiveCalls = BACKTRACK_MRV_FC(
                    csp, assignment, domains, neighborConstraints,
                    numBacktracks, numRecursiveCalls, verbose
                )

                if result is not None:
                    return result, numBacktracks, numRecursiveCalls

            restoreDomains(domains, savedDomains)
            if verbose:
                print("   Backtracking:", nextVariable, value)
            del assignment[nextVariable]
            numBacktracks += 1

        else:
            if verbose:
                print("   Backtracking:", nextVariable, value)
            del assignment[nextVariable]
            numBacktracks += 1

    return None, numBacktracks, numRecursiveCalls
