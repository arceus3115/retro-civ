from .ecs import ECS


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
        self.tiles_by_pos = {}
        self._generate_map()

    def _generate_map(self):
        for x in range(self.width):
            for y in range(self.height):
                tile = self.ecs.create()
                self.ecs.position[tile] = (x, y)
                self.ecs.terrain[tile] = "land"
                self.ecs.tile_owner[tile] = None
                self.tiles_by_pos[(x, y)] = tile

    def is_in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def get_tile_at(self, x, y):
        return self.tiles_by_pos.get((x, y))

    def claim_tile(self, x, y, country):
        tile = self.get_tile_at(x, y)
        if tile is not None:
            self.ecs.tile_owner[tile] = country
