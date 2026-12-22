import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # thư mục gốc của project

from include2.Type import *
from include2.Constraint import *
class CSP:
    def __init__(self,
                 variables: list[Variable],
                 domains: dict[Variable, list[DomainValue]],
                 constraints: list[Constraint]):
        self.variables = variables
        self.constraints = constraints
        self.domains = domains
