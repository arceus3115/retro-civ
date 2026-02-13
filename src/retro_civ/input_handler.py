from .commands import BuildCommand, MoveCommand
from .rules import owned_city_ids, owned_unit_ids


DIR_MAP = {
    "w": (0, 1),
    "a": (-1, 0),
    "s": (0, -1),
    "d": (1, 0),
}


def _read(prompt):
    try:
        return input(prompt).strip()
    except EOFError:
        return "quit"


def collect_player_commands(world, country):
    ecs = world.ecs
    commands = []
    moved_units = set()

    print(f"\n{country.name} command phase")
    print("Type: move, build, end, quit, help")

    while True:
        action = _read("> ").lower()
        if action in {"end", ""}:
            break
        if action == "quit":
            return commands, True
        if action == "help":
            print("move: issue one unit move (WASD)")
            print("build: queue a unit in a city")
            print("end: end your turn")
            print("quit: exit game")
            continue

        if action == "move":
            candidates = [
                eid
                for eid in owned_unit_ids(world, country)
                if eid not in moved_units and ecs.movement.get(eid, {}).get("points", 0) > 0
            ]
            if not candidates:
                print("No available units with movement points.")
                continue

            print("Units:")
            for eid in candidates:
                print(f"- {eid}: pos={ecs.position[eid]} type={ecs.unit_type[eid]}")

            entity_raw = _read("Unit ID: ")
            if not entity_raw.isdigit():
                print("Invalid unit id.")
                continue
            entity_id = int(entity_raw)
            if entity_id not in candidates:
                print("Unit not selectable this turn.")
                continue

            direction = _read("Direction (w/a/s/d): ").lower()
            if direction not in DIR_MAP:
                print("Invalid direction.")
                continue
            dx, dy = DIR_MAP[direction]
            commands.append(MoveCommand(country=country, entity_id=entity_id, dx=dx, dy=dy))
            moved_units.add(entity_id)
            print(f"Queued move for unit {entity_id}.")
            continue

        if action == "build":
            cities = owned_city_ids(world, country)
            if not cities:
                print("No owned cities.")
                continue

            print("Cities:")
            for city_id in cities:
                queue = ecs.production.get(city_id, {}).get("queue", [])
                print(f"- {city_id}: pos={ecs.position[city_id]} queue={queue}")

            city_raw = _read("City ID: ")
            if not city_raw.isdigit():
                print("Invalid city id.")
                continue
            city_id = int(city_raw)
            if city_id not in cities:
                print("City not owned.")
                continue

            unit_type = _read("Unit type (warrior/scout): ").lower()
            if unit_type not in {"warrior", "scout"}:
                print("Invalid unit type.")
                continue
            commands.append(BuildCommand(country=country, city_id=city_id, unit_type=unit_type))
            print(f"Queued build {unit_type} in city {city_id}.")
            continue

        print("Unknown command. Type help for options.")

    return commands, False
