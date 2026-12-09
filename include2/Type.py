type RobotNumber = int
type SlotNumber = int
type SlotDuration = float
type TaskName = str
type DomainValue = tuple[RobotNumber, SlotNumber]
type Assignment = dict[TaskName, DomainValue]
type Variable = str