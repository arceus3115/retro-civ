class EconomySystem:
    @staticmethod
    def update(world):
        ecs = world.ecs
        for eid, resource in ecs.resource_node.items():
            owner = ecs.owner.get(eid)
            if owner:
                owner.resources[resource["type"]] += resource["yield"]
                print(f"{owner.name} gained {resource['yield']} {resource['type']}")
