from retro_civ.game import (
    CombatSystem,
    Country,
    EconomySystem,
    MovementSystem,
    ProductionSystem,
    World,
    create_city,
    create_warrior,
)


def test_world_generates_land_tiles_for_all_positions():
    world = World(3, 2)

    assert len(world.ecs.terrain) == 6
    assert len(world.ecs.position) == 6
    assert set(world.ecs.terrain.values()) == {"land"}


def test_movement_system_moves_entity_right_and_caps_at_world_edge():
    world = World(2, 1)
    country = Country("Rome")
    warrior = create_warrior(world, country, 0, 0)

    MovementSystem.update(world)
    MovementSystem.update(world)

    assert world.ecs.position[warrior] == (1, 0)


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
    world.ecs.production[city]["queue"].append("settler")

    ProductionSystem.update(world)

    assert world.ecs.production[city]["queue"] == ["settler"]
