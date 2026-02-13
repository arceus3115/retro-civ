from .commands import BuildCommand, MoveCommand
from .systems import MovementSystem, ProductionSystem


class CommandProcessor:
    @staticmethod
    def process(world, command):
        if isinstance(command, MoveCommand):
            MovementSystem.execute_move(world, command)
            return
        if isinstance(command, BuildCommand):
            ProductionSystem.execute_build(world, command)
            return
        raise ValueError(f"Unsupported command type: {type(command).__name__}")
