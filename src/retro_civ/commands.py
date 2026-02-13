from dataclasses import dataclass

from .models import Country


@dataclass
class Command:
    country: Country


@dataclass
class MoveCommand(Command):
    entity_id: int
    dx: int
    dy: int


@dataclass
class BuildCommand(Command):
    city_id: int
    unit_type: str


class PlayerCommandQueue:
    def __init__(self):
        self._queues = {}

    def enqueue(self, command):
        self._queues.setdefault(command.country, []).append(command)

    def pop_country_commands(self, country):
        return self._queues.pop(country, [])
