import random

from .commands import MoveCommand
from .rules import owned_unit_ids


class RandomAIOpponent:
    def __init__(self, seed=1337):
        self._rng = random.Random(seed)
        self._directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]

    def commands_for_country(self, world, country):
        commands = []
        for entity_id in owned_unit_ids(world, country):
            dx, dy = self._rng.choice(self._directions)
            commands.append(MoveCommand(country=country, entity_id=entity_id, dx=dx, dy=dy))
        return commands
