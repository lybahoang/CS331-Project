from Module2.Module2UI import Module2UI


class SimulatorUI(Module2UI):
    DEFAULT_TITLE = "Intelligent Warehouse Robot Management System"

    def __init__(self, title=DEFAULT_TITLE, **kwargs):
        super().__init__(title=title, **kwargs)