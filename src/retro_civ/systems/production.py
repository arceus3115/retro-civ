from ..data import load_unit_definitions
from ..factories import create_unit, find_open_position_near


class ProductionSystem:
    @staticmethod
    def execute_build(world, command):
        ecs = world.ecs
        city_id = command.city_id
        if city_id not in ecs.production:
            return
        if city_id not in ecs.owner or ecs.owner[city_id] is not command.country:
            return
        ecs.production[city_id]["queue"].append(command.unit_type)

    @staticmethod
    def update(world):
        ecs = world.ecs
        unit_definitions = load_unit_definitions()
        for eid, prod in ecs.production.items():
            if prod["queue"]:
                item = prod["queue"].pop(0)
                owner = ecs.owner.get(eid)
                city_pos = ecs.position.get(eid)
                if owner and city_pos and item in unit_definitions:
                    spawn_pos = find_open_position_near(world, city_pos)
                    if spawn_pos:
                        create_unit(
                            world,
                            owner,
                            item,
                            spawn_pos[0],
                            spawn_pos[1],
                            unit_definitions,
                        )
                        print(f"City {eid} produced {item}")
                    else:
                        prod["queue"].insert(0, item)
                        print(f"City {eid} could not deploy {item}; queue retained")
                else:
                    print(f"City {eid} produced {item}")
