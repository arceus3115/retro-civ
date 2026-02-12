"""Hybrid ECS 8-bit style civilization skeleton."""


class ECS:
    def __init__(self):
        self._next_id = 1
        self.entities = set()

        # Component stores
        self.position = {}
        self.health = {}
        self.movement = {}
        self.combat = {}
        self.owner = {}
        self.population = {}
        self.production = {}
        self.terrain = {}
        self.resource_node = {}

    def create(self):
        eid = self._next_id
        self._next_id += 1
        self.entities.add(eid)
        return eid

    def destroy(self, eid):
        self.entities.discard(eid)
        for store in (
            self.position,
            self.health,
            self.movement,
            self.combat,
            self.owner,
            self.population,
            self.production,
            self.terrain,
            self.resource_node,
        ):
            store.pop(eid, None)


class Country:
    def __init__(self, name):
        self.name = name
        self.resources = {"grain": 0, "metal": 0}
        self.entities = set()


class World:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.ecs = ECS()
        self.countries = []
        self._generate_map()

    def _generate_map(self):
        for x in range(self.width):
            for y in range(self.height):
                tile = self.ecs.create()
                self.ecs.position[tile] = (x, y)
                self.ecs.terrain[tile] = "land"


class TurnManager:
    def __init__(self):
        self.turn = 1

    def run_turn(self, world):
        print(f"\n--- Turn {self.turn} ---")

        MovementSystem.update(world)
        CombatSystem.update(world)
        EconomySystem.update(world)
        ProductionSystem.update(world)

        self.turn += 1


class Game:
    def __init__(self, width=5, height=5):
        self.world = World(width, height)
        self.turn_manager = TurnManager()
        self.running = True

    def run(self, max_turns=5):
        for _ in range(max_turns):
            self.turn_manager.run_turn(self.world)


class MovementSystem:
    @staticmethod
    def update(world):
        ecs = world.ecs
        for eid, move in ecs.movement.items():
            del move  # Placeholder: movement points are not consumed yet.
            if eid in ecs.position:
                x, y = ecs.position[eid]
                new_pos = (min(x + 1, world.width - 1), y)
                ecs.position[eid] = new_pos
                print(f"Entity {eid} moved to {new_pos}")


class CombatSystem:
    @staticmethod
    def update(world):
        ecs = world.ecs
        for eid in list(ecs.health.keys()):
            if ecs.health[eid]["current"] <= 0:
                print(f"Entity {eid} died")
                ecs.destroy(eid)


class EconomySystem:
    @staticmethod
    def update(world):
        ecs = world.ecs
        for eid, resource in ecs.resource_node.items():
            owner = ecs.owner.get(eid)
            if owner:
                owner.resources[resource["type"]] += resource["yield"]
                print(f"{owner.name} gained {resource['yield']} {resource['type']}")


class ProductionSystem:
    @staticmethod
    def update(world):
        ecs = world.ecs
        for eid, prod in ecs.production.items():
            if prod["queue"]:
                item = prod["queue"].pop(0)
                print(f"City {eid} produced {item}")


def create_warrior(world, country, x, y):
    ecs = world.ecs
    eid = ecs.create()

    ecs.position[eid] = (x, y)
    ecs.health[eid] = {"current": 10, "max": 10}
    ecs.movement[eid] = {"points": 1}
    ecs.combat[eid] = {"attack": 3, "defense": 2}
    ecs.owner[eid] = country

    country.entities.add(eid)
    print(f"{country.name} created Warrior {eid} at {(x, y)}")
    return eid


def create_city(world, country, x, y):
    ecs = world.ecs
    eid = ecs.create()

    ecs.position[eid] = (x, y)
    ecs.population[eid] = {"size": 1}
    ecs.production[eid] = {"queue": ["warrior"]}
    ecs.owner[eid] = country

    country.entities.add(eid)
    print(f"{country.name} founded City {eid} at {(x, y)}")
    return eid


def bootstrap_game():
    game = Game()
    rome = Country("Rome")
    egypt = Country("Egypt")
    game.world.countries.extend([rome, egypt])
    create_city(game.world, rome, 1, 1)
    create_warrior(game.world, rome, 0, 0)
    return game


def main():
    game = bootstrap_game()
    game.run()


if __name__ == "__main__":
    main()
