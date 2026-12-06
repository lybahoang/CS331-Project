class State:
    def __init__(self, row, col):
        self.row = row
        self.col = col

    def __eq__(self, other):
        if not isinstance(other, State):
            return False
        return (self.row == other.row) and (self.col == other.col)

    def __hash__(self):
        return hash((self.row, self.col))
    
    def __repr__(self):
        return (f"({self.row}, {self.col})")