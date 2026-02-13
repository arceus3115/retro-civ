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
        self.tile_owner = {}
        self.unit_type = {}
        self.combat_events = []
        self.move_intents = {}

    def create(self):
        eid = self._next_id
        self._next_id += 1
        self.entities.add(eid)
        return eid

    def destroy(self, eid):
        self.entities.discard(eid)
        owner = self.owner.get(eid)
        if owner:
            owner.entities.discard(eid)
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
            self.tile_owner,
            self.unit_type,
            self.move_intents,
        ):
            store.pop(eid, None)
