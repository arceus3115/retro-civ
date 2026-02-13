from ..factories import issue_move_intent


class MovementSystem:
    @staticmethod
    def execute_move(world, command):
        ecs = world.ecs
        eid = command.entity_id
        if eid not in ecs.position:
            return
        if eid not in ecs.owner or ecs.owner[eid] is not command.country:
            return
        if eid in ecs.move_intents:
            return
        issue_move_intent(world, eid, command.dx, command.dy)

    @staticmethod
    def update(world):
        ecs = world.ecs
        occupancy = {}
        engaged_entities = set()
        for eid, pos in ecs.position.items():
            if eid in ecs.terrain:
                continue
            occupancy.setdefault(pos, []).append(eid)

        for eid, (dx, dy) in list(ecs.move_intents.items()):
            if eid not in ecs.position:
                continue
            if eid in engaged_entities:
                continue
            if eid not in ecs.movement:
                continue

            x, y = ecs.position[eid]
            if ecs.movement[eid]["points"] <= 0:
                print(f"Entity {eid} has no movement points")
                continue

            target = (x + dx, y + dy)
            if not world.is_in_bounds(target[0], target[1]):
                print(f"Entity {eid} blocked by world bounds at {target}")
                continue

            blockers = [other for other in occupancy.get(target, []) if other != eid]
            if blockers:
                blocker = blockers[0]
                attacker_owner = ecs.owner.get(eid)
                defender_owner = ecs.owner.get(blocker)
                can_fight = (
                    eid in ecs.combat
                    and blocker in ecs.combat
                    and attacker_owner
                    and defender_owner
                    and attacker_owner is not defender_owner
                )
                if can_fight:
                    event = (eid, blocker)
                    reverse_event = (blocker, eid)
                    if event not in ecs.combat_events and reverse_event not in ecs.combat_events:
                        ecs.combat_events.append(event)
                    engaged_entities.add(eid)
                    engaged_entities.add(blocker)
                    print(f"Entity {eid} engages Entity {blocker} at {target}")
                else:
                    print(f"Entity {eid} blocked at {target}")
                continue

            if target != (x, y):
                occupancy[(x, y)].remove(eid)
                occupancy.setdefault(target, []).append(eid)
                ecs.position[eid] = target
                ecs.movement[eid]["points"] -= 1

                owner = ecs.owner.get(eid)
                if owner:
                    world.claim_tile(target[0], target[1], owner)
                print(f"Entity {eid} moved to {target}")
        ecs.move_intents = {}
