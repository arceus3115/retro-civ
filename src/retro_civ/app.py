from .ai import RandomAIOpponent
from .commands import PlayerCommandQueue
from .factories import create_city, create_warrior
from .input_handler import collect_player_commands
from .models import Country, World
from .processing import CommandProcessor
from .renderer import render, render_country_status
from .rules import check_winner, reset_movement_points
from .systems import CombatSystem, EconomySystem, MovementSystem, ProductionSystem


class TurnManager:
    def __init__(self):
        self.turn = 1

    def run_turn(self, world, command_queue):
        print(f"\n--- Turn {self.turn} ---")
        reset_movement_points(world)

        for country in world.countries:
            commands = command_queue.pop_country_commands(country)
            for command in commands:
                CommandProcessor.process(world, command)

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

    def run(self, max_turns=5, command_provider=None):
        for _ in range(max_turns):
            command_queue = PlayerCommandQueue()
            if command_provider:
                commands = command_provider(self.world, self.turn_manager.turn) or []
                for command in commands:
                    command_queue.enqueue(command)
            self.turn_manager.run_turn(self.world, command_queue)


def bootstrap_game():
    game = Game()
    rome = Country("Rome")
    egypt = Country("Egypt")
    game.world.countries.extend([rome, egypt])
    create_city(game.world, rome, 1, 1)
    create_warrior(game.world, rome, 0, 0)
    create_city(game.world, egypt, 3, 3)
    create_warrior(game.world, egypt, 4, 4)
    return game


def main():
    game = bootstrap_game()
    player_country = game.world.countries[0]
    ai_countries = game.world.countries[1:]
    ai = RandomAIOpponent(seed=1337)

    while game.running:
        print(f"\n=== Turn {game.turn_manager.turn} ===")
        render(game.world)
        render_country_status(game.world)

        player_commands, wants_quit = collect_player_commands(game.world, player_country)
        if wants_quit:
            print("Game ended by player.")
            break

        queue = PlayerCommandQueue()
        for command in player_commands:
            queue.enqueue(command)
        for ai_country in ai_countries:
            for command in ai.commands_for_country(game.world, ai_country):
                queue.enqueue(command)

        game.turn_manager.run_turn(game.world, queue)

        winner = check_winner(game.world)
        if winner:
            print(f"\nVictory: {winner.name} wins by eliminating enemy units.")
            render(game.world)
            render_country_status(game.world)
            break
