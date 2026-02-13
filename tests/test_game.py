from retro_civ.game import (
    BuildCommand,
    CombatSystem,
    CommandProcessor,
    Country,
    EconomySystem,
    MoveCommand,
    MovementSystem,
    PlayerCommandQueue,
    ProductionSystem,
    TurnManager,
    World,
    check_winner,
    create_unit,
    create_city,
    create_warrior,
    load_unit_definitions,
)


def test_world_generates_land_tiles_for_all_positions():
    world = World(3, 2)

    assert len(world.ecs.terrain) == 6
    assert len(world.ecs.position) == 6
    assert set(world.ecs.terrain.values()) == {"land"}
    assert len(world.ecs.tile_owner) == 6
    assert set(world.ecs.tile_owner.values()) == {None}


def test_movement_system_applies_explicit_intent_and_claims_tile():
    world = World(3, 1)
    country = Country("Rome")
    warrior = create_warrior(world, country, 0, 0)
    moved_tile = world.get_tile_at(1, 0)
    command = MoveCommand(country=country, entity_id=warrior, dx=1, dy=0)

    CommandProcessor.process(world, command)
    MovementSystem.update(world)

    assert world.ecs.position[warrior] == (1, 0)
    assert world.ecs.tile_owner[moved_tile] is country
    assert world.ecs.movement[warrior]["points"] == 0


def test_movement_system_does_not_move_without_intent():
    world = World(3, 1)
    country = Country("Rome")
    warrior = create_warrior(world, country, 0, 0)

    MovementSystem.update(world)

    assert world.ecs.position[warrior] == (0, 0)


def test_movement_system_blocks_friendly_collision():
    world = World(3, 1)
    country = Country("Rome")
    lead = create_warrior(world, country, 0, 0)
    block = create_warrior(world, country, 1, 0)

    CommandProcessor.process(world, MoveCommand(country=country, entity_id=lead, dx=1, dy=0))
    CommandProcessor.process(world, MoveCommand(country=country, entity_id=block, dx=1, dy=0))
    MovementSystem.update(world)

    assert world.ecs.position[lead] == (0, 0)
    assert world.ecs.position[block] == (2, 0)


def test_combat_resolution_is_triggered_by_enemy_collision():
    world = World(3, 1)
    rome = Country("Rome")
    egypt = Country("Egypt")
    attacker = create_warrior(world, rome, 0, 0)
    defender = create_warrior(world, egypt, 1, 0)

    CommandProcessor.process(world, MoveCommand(country=rome, entity_id=attacker, dx=1, dy=0))
    CommandProcessor.process(world, MoveCommand(country=egypt, entity_id=defender, dx=1, dy=0))
    MovementSystem.update(world)
    CombatSystem.update(world)

    assert world.ecs.position[attacker] == (0, 0)
    assert world.ecs.position[defender] == (1, 0)
    assert world.ecs.health[attacker]["current"] == 9
    assert world.ecs.health[defender]["current"] == 9


def test_movement_system_blocks_out_of_bounds_intent():
    world = World(2, 1)
    country = Country("Rome")
    warrior = create_warrior(world, country, 0, 0)

    CommandProcessor.process(world, MoveCommand(country=country, entity_id=warrior, dx=-1, dy=0))
    MovementSystem.update(world)

    assert world.ecs.position[warrior] == (0, 0)


def test_turn_manager_resets_movement_points_each_turn():
    world = World(3, 1)
    country = Country("Rome")
    world.countries.append(country)
    warrior = create_warrior(world, country, 0, 0)
    world.ecs.movement[warrior]["points"] = 0
    queue = PlayerCommandQueue()
    turn_manager = TurnManager()

    turn_manager.run_turn(world, queue)

    assert world.ecs.movement[warrior]["points"] == world.ecs.movement[warrior]["max_points"]


def test_multiple_move_commands_for_same_unit_in_turn_use_first_command_only():
    world = World(3, 3)
    country = Country("Rome")
    warrior = create_warrior(world, country, 1, 1)

    CommandProcessor.process(world, MoveCommand(country=country, entity_id=warrior, dx=1, dy=0))
    CommandProcessor.process(world, MoveCommand(country=country, entity_id=warrior, dx=0, dy=1))
    MovementSystem.update(world)

    assert world.ecs.position[warrior] == (2, 1)


def test_combat_system_removes_dead_entities_from_all_components():
    world = World(2, 2)
    country = Country("Rome")
    warrior = create_warrior(world, country, 0, 0)
    world.ecs.health[warrior]["current"] = 0

    CombatSystem.update(world)

    assert warrior not in world.ecs.entities
    assert warrior not in world.ecs.position
    assert warrior not in world.ecs.health
    assert warrior not in world.ecs.owner
    assert warrior not in country.entities


def test_economy_system_adds_resource_yield_to_owner_country():
    world = World(2, 2)
    country = Country("Egypt")
    resource_tile = world.ecs.create()
    world.ecs.resource_node[resource_tile] = {"type": "grain", "yield": 3}
    world.ecs.owner[resource_tile] = country

    EconomySystem.update(world)

    assert country.resources["grain"] == 3


def test_production_system_consumes_first_queue_item():
    world = World(3, 3)
    country = Country("Rome")
    city = create_city(world, country, 1, 1)
    world.ecs.production[city]["queue"] = ["scout", "warrior"]

    ProductionSystem.update(world)

    produced_units = [
        eid
        for eid in world.ecs.unit_type
        if world.ecs.owner.get(eid) is country
    ]
    assert world.ecs.production[city]["queue"] == ["warrior"]
    assert len(produced_units) == 1
    assert world.ecs.unit_type[produced_units[0]] == "scout"


def test_build_command_adds_unit_to_city_production_queue():
    world = World(3, 3)
    country = Country("Rome")
    city = create_city(world, country, 1, 1)
    world.ecs.production[city]["queue"] = []

    CommandProcessor.process(
        world,
        BuildCommand(country=country, city_id=city, unit_type="scout"),
    )

    assert world.ecs.production[city]["queue"] == ["scout"]


def test_turn_manager_processes_commands_by_country_order():
    world = World(4, 1)
    rome = Country("Rome")
    egypt = Country("Egypt")
    world.countries.extend([rome, egypt])
    rome_unit = create_warrior(world, rome, 0, 0)
    egypt_unit = create_warrior(world, egypt, 2, 0)
    queue = PlayerCommandQueue()

    queue.enqueue(MoveCommand(country=egypt, entity_id=egypt_unit, dx=1, dy=0))
    queue.enqueue(MoveCommand(country=rome, entity_id=rome_unit, dx=1, dy=0))

    turn_manager = TurnManager()
    turn_manager.run_turn(world, queue)

    assert world.ecs.position[rome_unit] == (1, 0)
    assert world.ecs.position[egypt_unit] == (3, 0)


def test_check_winner_returns_country_when_only_one_has_units():
    world = World(3, 3)
    rome = Country("Rome")
    egypt = Country("Egypt")
    world.countries.extend([rome, egypt])
    create_warrior(world, rome, 0, 0)

    winner = check_winner(world)

    assert winner is rome


def test_create_unit_uses_data_from_units_json():
    world = World(3, 3)
    country = Country("Rome")
    unit_definitions = load_unit_definitions()

    scout = create_unit(world, country, "scout", 0, 0, unit_definitions)

    assert world.ecs.unit_type[scout] == "scout"
    assert world.ecs.health[scout] == {"current": 6, "max": 6}
    assert world.ecs.movement[scout]["points"] == 2
    assert world.ecs.movement[scout]["max_points"] == 2
    assert world.ecs.combat[scout] == {"attack": 2, "defense": 1}
