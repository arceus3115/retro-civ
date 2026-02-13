"""Engine service layer for UI adapters."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import uuid4

from .ai import RandomAIOpponent
from .app import Game, bootstrap_game
from .commands import BuildCommand, MoveCommand, PlayerCommandQueue
from .models import Country, World
from .rules import check_winner


def _country_by_name(world: World, name: str) -> Country:
    for country in world.countries:
        if country.name == name:
            return country
    raise ValueError(f"Unknown country: {name}")


def _parse_command(world: World, player_country_name: str, payload: dict):
    command_type = payload.get("type")
    country_name = payload.get("country") or player_country_name
    country = _country_by_name(world, country_name)

    if command_type == "move":
        required_fields = ("entity_id", "dx", "dy")
        missing = [field for field in required_fields if field not in payload]
        if missing:
            raise ValueError(f"Missing move fields: {', '.join(missing)}")
        return MoveCommand(
            country=country,
            entity_id=int(payload["entity_id"]),
            dx=int(payload["dx"]),
            dy=int(payload["dy"]),
        )

    if command_type == "build":
        required_fields = ("city_id", "unit_type")
        missing = [field for field in required_fields if field not in payload]
        if missing:
            raise ValueError(f"Missing build fields: {', '.join(missing)}")
        return BuildCommand(
            country=country,
            city_id=int(payload["city_id"]),
            unit_type=str(payload["unit_type"]),
        )

    raise ValueError(f"Unsupported command type: {command_type}")


def serialize_world(world: World) -> dict:
    ecs = world.ecs
    countries = []
    for country in world.countries:
        countries.append(
            {
                "name": country.name,
                "resources": dict(country.resources),
                "entity_ids": sorted(country.entities),
            }
        )

    units = []
    cities = []
    for entity_id, owner in ecs.owner.items():
        owner_name = owner.name if owner else None
        position = ecs.position.get(entity_id)
        if entity_id in ecs.unit_type:
            units.append(
                {
                    "id": entity_id,
                    "owner": owner_name,
                    "type": ecs.unit_type[entity_id],
                    "position": position,
                    "health": ecs.health.get(entity_id),
                    "movement": ecs.movement.get(entity_id),
                }
            )
        if entity_id in ecs.population:
            cities.append(
                {
                    "id": entity_id,
                    "owner": owner_name,
                    "position": position,
                    "population": ecs.population.get(entity_id),
                    "production": ecs.production.get(entity_id),
                }
            )

    tiles = []
    for tile_id, terrain in ecs.terrain.items():
        owner = ecs.tile_owner.get(tile_id)
        tiles.append(
            {
                "id": tile_id,
                "position": ecs.position.get(tile_id),
                "terrain": terrain,
                "owner": owner.name if owner else None,
            }
        )

    return {
        "width": world.width,
        "height": world.height,
        "countries": countries,
        "units": units,
        "cities": cities,
        "tiles": tiles,
    }


@dataclass
class EngineSession:
    session_id: str
    game: Game
    player_country_name: str
    ai: RandomAIOpponent

    def snapshot(self) -> dict:
        winner = check_winner(self.game.world)
        return {
            "session_id": self.session_id,
            "turn": self.game.turn_manager.turn,
            "winner": winner.name if winner else None,
            "world": serialize_world(self.game.world),
        }

    def advance_turn(self, command_payloads: list[dict]) -> dict:
        world = self.game.world
        queue = PlayerCommandQueue()

        for payload in command_payloads:
            queue.enqueue(_parse_command(world, self.player_country_name, payload))

        for country in world.countries:
            if country.name == self.player_country_name:
                continue
            for command in self.ai.commands_for_country(world, country):
                queue.enqueue(command)

        self.game.turn_manager.run_turn(world, queue)
        return self.snapshot()


class SessionStore:
    def __init__(self):
        self._sessions: dict[str, EngineSession] = {}

    def create(self) -> EngineSession:
        session_id = uuid4().hex
        game = bootstrap_game()
        player_country_name = game.world.countries[0].name
        session = EngineSession(
            session_id=session_id,
            game=game,
            player_country_name=player_country_name,
            ai=RandomAIOpponent(seed=1337),
        )
        self._sessions[session_id] = session
        return session

    def get(self, session_id: str) -> EngineSession | None:
        return self._sessions.get(session_id)
