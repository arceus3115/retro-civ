from retro_civ.app import Game
from retro_civ.factories import create_warrior
from retro_civ.models import Country
from retro_civ.service import EngineSession, SessionStore, serialize_world


class NoAi:
    def commands_for_country(self, world, country):
        return []


def test_serialize_world_includes_tiles_units_and_countries():
    game = Game(width=2, height=1)
    rome = Country("Rome")
    game.world.countries.append(rome)
    create_warrior(game.world, rome, 0, 0)

    payload = serialize_world(game.world)

    assert payload["width"] == 2
    assert payload["height"] == 1
    assert payload["countries"][0]["name"] == "Rome"
    assert len(payload["tiles"]) == 2
    assert len(payload["units"]) == 1


def test_engine_session_advances_turn_with_player_command():
    game = Game(width=3, height=1)
    rome = Country("Rome")
    game.world.countries.append(rome)
    warrior = create_warrior(game.world, rome, 0, 0)
    session = EngineSession(
        session_id="test-session",
        game=game,
        player_country_name="Rome",
        ai=NoAi(),
    )

    state = session.advance_turn(
        [{"type": "move", "entity_id": warrior, "dx": 1, "dy": 0}]
    )

    assert game.world.ecs.position[warrior] == (1, 0)
    assert state["turn"] == 2


def test_engine_session_rejects_unknown_command_type():
    game = Game(width=2, height=1)
    rome = Country("Rome")
    game.world.countries.append(rome)
    session = EngineSession(
        session_id="test-session",
        game=game,
        player_country_name="Rome",
        ai=NoAi(),
    )

    try:
        session.advance_turn([{"type": "teleport"}])
    except ValueError as exc:
        assert "Unsupported command type" in str(exc)
        return

    raise AssertionError("Expected ValueError for unsupported command type")


def test_session_store_creates_bootstrap_session():
    store = SessionStore()

    session = store.create()
    stored = store.get(session.session_id)

    assert stored is session
    assert session.snapshot()["session_id"] == session.session_id
