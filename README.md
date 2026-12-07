# How to run Module 1: python Module1.py

# What needs to be done on Module 1:
1. implement DFS: DFS.py in algorithms/
2. implement BFS: BFS.py in algorithms/
3. implement UCS: UCS.py in algorithms/
4. implement Greedy: GreedyBFS.py in algorithms/

# Classes
1. **Robot**: Represent a robot, whose attributes:
    + name: robot number/name such as 1, 2, 3, ...
    + depotLocation: the depot in which the robot starts (row, col)
    + reachableGoals: a dictionary of pair {(row, col) : Result}

2. **Slot**: Represent a time slot, whose attributes:
    + number: slot number such as 1, 2, 3, ...
    + duration: slot duration in minutes

3. **Task**: Represent a task, whose attributes
    + name: task name such as A, B, C, ...
    + pickupLocation: the pickup location of the task in the map (row, col)
    + possibleSlots: a list of slot numbers, such as 1, 2, 3, ... that can be assigned to the tasks 
    + possibleRobots: a list of robot numbers, such as 1, 2, 3, ... that can be assigned to the tasks
    + assignedSlot: the slot that is assigned to the task (a Slot object)
    + assignedRobot: the robot that is assigned to the task (a Robot object)


4. **Map**: Represent a map, whose attributes
    + rows: number of rows
    + columns: number of columns
    + blockedCells: a list of (row, col) of blocked cells
    + robotPositions: a dictionary of pairs {robotNumber : (row, col)}
    + pickupPositions: a dictionary of paris {pickupTaskName : (row, col)}
    + costs: a dictionary of {(row, col) : cost}

5. **Result**: Represent a searching result of an algorithm, whose attributes
    + algorithm: the algorithm name, such as A*, BFS, DFS, ...
    + cost: oneway cost to the goal
    + solution: the path to the goal - a list of (row, col)
    + moves: actions to the goal - a list of strings
    + expanded: cells that the algorithm expanded when it was searching - a list of (row, col)
    + time_ms: the runtime of the algorithm in milliseconds

6. **Selection**: Represents a selection of the user in Module1, whose attributes
    + algorithmName: the algorithm that the user has selected (string)
    + robotNumber: the robot number/name that the user has selected, such as 1, 2, ...
    + goalLetter: the pickup task that the user has selected, such as A, B, C, ...

**=> Workflow of Module 1**
    1. User configures a map => Store in a Map object
    2. User selects an algorithm, a robot, and a goal => Store in a Selection object
    3. User click Submit => Map and Selection objects are sent to a handler
    4. The handler passes Map and Selection to runSearch() method of the PathPlanner
    5. The PathPlanner runs the search and returns a Result object to the handler
    6. The handler tells the UI to displays the searching result.