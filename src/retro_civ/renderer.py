from .rules import owned_city_ids


UNIT_SYMBOLS = {
    "warrior": "W",
    "scout": "S",
}


def _country_marker(country):
    if not country:
        return "."
    return country.name[0].lower()


def render(world):
    ecs = world.ecs
    unit_positions = {}
    for eid in sorted(ecs.unit_type):
        if eid in ecs.position and eid in ecs.entities:
            unit_positions[ecs.position[eid]] = eid

    city_positions = {}
    for eid in sorted(ecs.population):
        if eid in ecs.position and eid in ecs.entities:
            city_positions[ecs.position[eid]] = eid

    print("\nMap:")
    for y in reversed(range(world.height)):
        row = []
        for x in range(world.width):
            tile = world.get_tile_at(x, y)
            terrain = ecs.terrain.get(tile, "land")
            owner = ecs.tile_owner.get(tile)
            owner_marker = _country_marker(owner)
            cell_symbol = "~" if terrain == "water" else "."

            if (x, y) in city_positions:
                cell_symbol = "C"
            if (x, y) in unit_positions:
                unit_id = unit_positions[(x, y)]
                unit_type = ecs.unit_type.get(unit_id, "")
                cell_symbol = UNIT_SYMBOLS.get(unit_type, "?")

            row.append(f"{cell_symbol}{owner_marker}")
        print(" ".join(row))


def render_country_status(world):
    ecs = world.ecs
    print("\nCountries:")
    for country in world.countries:
        city_count = len(owned_city_ids(world, country))
        unit_count = len(
            [
                eid
                for eid in ecs.unit_type
                if ecs.owner.get(eid) is country and eid in ecs.entities
            ]
        )
        print(
            f"- {country.name}: units={unit_count}, cities={city_count}, "
            f"resources={country.resources}"
        )
