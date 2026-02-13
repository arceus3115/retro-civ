def reset_movement_points(world):
    ecs = world.ecs
    for movement in ecs.movement.values():
        max_points = movement.get("max_points", movement.get("points", 0))
        movement["points"] = max_points


def owned_unit_ids(world, country):
    ecs = world.ecs
    return sorted(
        eid
        for eid in ecs.unit_type
        if ecs.owner.get(eid) is country and eid in ecs.entities
    )


def owned_city_ids(world, country):
    ecs = world.ecs
    return sorted(
        eid
        for eid in ecs.population
        if ecs.owner.get(eid) is country and eid in ecs.entities
    )


def check_winner(world):
    active = [country for country in world.countries if owned_unit_ids(world, country)]
    if len(active) == 1:
        return active[0]
    return None
