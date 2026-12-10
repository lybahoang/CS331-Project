from UI2 import SchedulingInterface
from include.PathPlanner import *
from Module1 import on_submit1
from include2.TaskScheduler import *
import random

def on_schedule(map : Map,
                slots : dict[SlotNumber, SlotDuration],
                unaryConstraints : dict[str, dict[any, list]],
                binaryConstraints : dict[str, dict[any, list]],
                algorithm : str,
                details : bool = False) -> SchedulingResult:
    # Get the PathPlanner in Module 1 to compute the costs that each robot goes
    # to the pickup locations
    robotsAbilities = PathPlanner(map).computePaths()

    # # display tasks in terminal
    # print(f"\nTasks: {set(map.pickupPositions.keys())}")
    # # display slots in terminal
    # print(f"Slots: {slots}")
    # # display robots in terminal
    # print(f"Robots: {set(map.robotPositions.keys())}")
    # # display abilities of robots in terminal
    # print("Abilities of robots:", robotsAbilities)
    # # display constraints in terminal
    # print("Unary constraints:", unaryConstraints)
    # print("Binary constraints:", binaryConstraints)

    # shuffle the list of tasks and robots to have different solutions every
    # time user clicks on the schedule button.
    tasks = list(map.pickupPositions.keys())
    robots = list(map.robotPositions.keys())
    random.shuffle(tasks)
    random.shuffle(robots)
    print(tasks)
    print(robots)
    scheduler : TaskScheduler = TaskScheduler(
        tasks, slots, robots,
        robotsAbilities,
        unaryConstraints,
        binaryConstraints,
        details)
    schedulingResult : SchedulingResult = scheduler.schedule(algorithm)

    # Display the scheduling result on the terminal
    # print("\n--- Scheduling result ---")
    # print("Status:", "infeasible" if not schedulingResult.schedule else "feasible")
    # print("Solution:")
    # for robotNumber, assignedWork in schedulingResult.schedule.items():
    #     for taskName, slotNumber, _, _ in assignedWork:
    #         print(f"Robot {robotNumber}: Task {taskName}, Slot {slotNumber}")
    
    # print("Number of backtracks: ", schedulingResult.numBacktracks)
    # print("Number of recursive calls: ", schedulingResult.numRecursiveCalls)
    # print(f"Runtime (ms): {schedulingResult.runtime:.4f}", )

    return schedulingResult
    


def main():
    ui = SchedulingInterface(
        on_schedule=on_schedule,
        on_submit1=on_submit1
    )
    ui.run()


if __name__ == '__main__':
    main()