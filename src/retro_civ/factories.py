from .data import load_unit_definitions


def find_open_position_near(world, origin):
    ecs = world.ecs
    occupied = {
        pos
        for eid, pos in ecs.position.items()
        if eid not in ecs.terrain
    }
    checks = (
        (0, 0),
        (1, 0),
        (0, 1),
        (-1, 0),
        (0, -1),
    )
    for dx, dy in checks:
        x = origin[0] + dx
        y = origin[1] + dy
        if world.is_in_bounds(x, y) and (x, y) not in occupied:
            return (x, y)
    return None


def issue_move_intent(world, entity_id, dx, dy):
    if abs(dx) + abs(dy) != 1:
        raise ValueError("Movement intent must be cardinal and exactly one tile")
    world.ecs.move_intents[entity_id] = (dx, dy)


def create_unit(world, country, unit_type, x, y, unit_definitions=None):
    ecs = world.ecs
    unit_definitions = unit_definitions or load_unit_definitions()
    if unit_type not in unit_definitions:
        raise ValueError(f"Unknown unit type: {unit_type}")

    data = unit_definitions[unit_type]
    eid = ecs.create()

    ecs.position[eid] = (x, y)
    ecs.unit_type[eid] = unit_type
    ecs.health[eid] = {"current": data["health"], "max": data["health"]}
    ecs.movement[eid] = {
        "points": data["movement_points"],
        "max_points": data["movement_points"],
    }
    ecs.combat[eid] = {"attack": data["attack"], "defense": data["defense"]}
    ecs.owner[eid] = country

    country.entities.add(eid)
    world.claim_tile(x, y, country)
    print(f"{country.name} created {unit_type.capitalize()} {eid} at {(x, y)}")
    return eid


def create_warrior(world, country, x, y):
    return create_unit(world, country, "warrior", x, y)


def create_city(world, country, x, y):
    ecs = world.ecs
    eid = ecs.create()

    ecs.position[eid] = (x, y)
    ecs.population[eid] = {"size": 1}
    ecs.production[eid] = {"queue": ["warrior"]}
    ecs.owner[eid] = country

    country.entities.add(eid)
    world.claim_tile(x, y, country)
    print(f"{country.name} founded City {eid} at {(x, y)}")
    return eid
