"""Compatibility facade for retro_civ modules."""

from .app import Game, TurnManager, bootstrap_game, main
from .ai import RandomAIOpponent
from .commands import BuildCommand, Command, MoveCommand, PlayerCommandQueue
from .data import DEFAULT_UNITS_PATH, DATA_DIR, load_unit_definitions
from .ecs import ECS
from .factories import (
    create_city,
    create_unit,
    create_warrior,
    find_open_position_near,
    issue_move_intent,
)
from .input_handler import collect_player_commands
from .models import Country, World
from .processing import CommandProcessor
from .renderer import render, render_country_status
from .rules import check_winner, owned_city_ids, owned_unit_ids, reset_movement_points
from .service import EngineSession, SessionStore, serialize_world
from .systems import CombatSystem, EconomySystem, MovementSystem, ProductionSystem

__all__ = [
    "RandomAIOpponent",
    "BuildCommand",
    "CombatSystem",
    "Command",
    "CommandProcessor",
    "Country",
    "DATA_DIR",
    "DEFAULT_UNITS_PATH",
    "ECS",
    "EconomySystem",
    "EngineSession",
    "Game",
    "MoveCommand",
    "MovementSystem",
    "PlayerCommandQueue",
    "ProductionSystem",
    "SessionStore",
    "TurnManager",
    "World",
    "bootstrap_game",
    "create_city",
    "create_unit",
    "create_warrior",
    "collect_player_commands",
    "find_open_position_near",
    "check_winner",
    "issue_move_intent",
    "load_unit_definitions",
    "main",
    "owned_city_ids",
    "owned_unit_ids",
    "render",
    "render_country_status",
    "reset_movement_points",
    "serialize_world",
]
