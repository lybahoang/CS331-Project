import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include2.Type import *
from include.Slot import *

type RoundTripCost = float
class SchedulingResult:
    def __init__(self,
                 schedule   : dict[RobotNumber, list[tuple[TaskName, SlotNumber, SlotDuration, RoundTripCost]]],
                 numBacktracks      : int,
                 numRecursiveCalls  : int,
                 runtime    : float,
                 feasible   : bool):
        self.schedule = schedule
        self.numBacktracks = numBacktracks
        self.numRecursiveCalls = numRecursiveCalls
        self.runtime = runtime
        self.feasible = feasible
