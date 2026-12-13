from SimulatorUI import SimulatorUI
from Module1.Module1 import Module1Controller
from Module2.Module2 import Module2Controller

def main():
    controller1 = Module1Controller()
    controller2 = Module2Controller()
    ui = SimulatorUI(
        on_schedule=controller2.on_schedule,
        on_submit1=controller1.on_submit1,
        on_generate_new_csp_instance=controller2.on_generate_new_csp_instance
    )
    ui.run()

if __name__ == '__main__':
    main()