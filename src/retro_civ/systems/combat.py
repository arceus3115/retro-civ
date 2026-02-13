class CombatSystem:
    @staticmethod
    def update(world):
        ecs = world.ecs
        for attacker, defender in list(ecs.combat_events):
            if attacker not in ecs.entities or defender not in ecs.entities:
                continue
            if attacker not in ecs.health or defender not in ecs.health:
                continue
            if attacker not in ecs.combat or defender not in ecs.combat:
                continue

            attacker_stats = ecs.combat[attacker]
            defender_stats = ecs.combat[defender]

            damage_to_defender = max(1, attacker_stats["attack"] - defender_stats["defense"])
            damage_to_attacker = max(1, defender_stats["attack"] - attacker_stats["defense"])

            ecs.health[defender]["current"] -= damage_to_defender
            ecs.health[attacker]["current"] -= damage_to_attacker
            print(
                f"Combat {attacker}->{defender}: "
                f"{damage_to_defender}/{damage_to_attacker} damage"
            )
        ecs.combat_events = []

        for eid in list(ecs.health.keys()):
            if ecs.health[eid]["current"] <= 0:
                print(f"Entity {eid} died")
                ecs.destroy(eid)
