import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from Module2.Module2UI import Module2UI
from Module1.Module1 import Module1Controller
from include1.PathPlanner import *
from include1.Map import Map
from include2.TaskScheduler import TaskScheduler
from include2.SchedulingResult import SchedulingResult

class Module2Controller:
    def __init__(self):
        self.scheduler : TaskScheduler = None
        self.lastConfig = None

    def on_schedule(self,
                    map     : Map,
                    slots   : dict[SlotNumber, SlotDuration],
                    unaryConstraints    : dict[str, dict[any, list]],
                    binaryConstraints   : dict[str, list[tuple]],
                    algorithm   : str,
                    details     : bool = False) -> SchedulingResult:
        # Rebuild scheduler if inputs changed or it hasn't been created yet
        currentConfig = (map, slots, unaryConstraints, binaryConstraints)
        if self.scheduler is None or currentConfig != self.lastConfig:
            self.scheduler = self._build_scheduler(
                map, slots, unaryConstraints, binaryConstraints)
            self.lastConfig = currentConfig

        # Display the csp problem to the terminal for demonstration
        print("\n--------")
        self._print_csp_state()
        print("Algorithm:", algorithm)
        print()

        # Run the scheduling algorithm
        schedulingResult = self.scheduler.schedule(algorithm, details)

        # Return the scheduling result
        return schedulingResult
    

    def _build_scheduler(self,
                         map     : Map,
                         slots   : dict[SlotNumber, SlotDuration],
                         unaryConstraints    : dict[str, dict[any, list]],
                         binaryConstraints   : dict[str, list[tuple]]) -> TaskScheduler:
        robotsAbilities = PathPlanner(map).computePaths()
        return TaskScheduler(
            list(map.pickupPositions.keys()),
            slots,
            list(map.robotPositions.keys()),
            robotsAbilities,
            unaryConstraints,
            binaryConstraints
        )
        
    def _print_csp_state(self) -> None:
        if self.scheduler is None: return

        # Display the abilities of robots to the terminal
        previousRobot = None
        for (robot, task), roundTripCost in self.scheduler.robotsAbilities.items():
            if previousRobot is not None and robot != previousRobot: print()
            print(f"(R{robot}, {task}) - {roundTripCost} mins", end="   ")
            previousRobot = robot
        print()

        # Display the CSP problem to the terminal
        print("Variables: ", self.scheduler.csp.variables)
        for variable, values in self.scheduler.csp.domains.items():
            print(f"Domain of {variable}: ", values)
        for constraint in self.scheduler.csp.constraints:
            print(constraint)

    def on_generate_new_csp_instance(self) -> None:
        if self.scheduler is not None:
            self.scheduler.generate_new_csp_instance()


def main():
    controller1 = Module1Controller()
    controller2 = Module2Controller()
    ui = Module2UI(
        on_schedule=controller2.on_schedule,
        on_submit1=controller1.on_submit1,
        on_generate_new_csp_instance=controller2.on_generate_new_csp_instance
    )
    ui.run()


if __name__ == '__main__':
    main()