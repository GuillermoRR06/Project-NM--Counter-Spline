"""Estado de la partida"""
import random

MAX_HEALTH = 100
DAMAGE = 25

# Región de movimiento de cada jugador: (x_min, x_max, y_min, y_max)
REGIONS = {1: (-9, -3, -8, 8), 2: (3, 9, -8, 8)}

class GameState:

    def __init__(self):
        self.current = 1
        self.health = {p: MAX_HEALTH for p in REGIONS}
        self.histories = {p: [] for p in REGIONS}
        self.positions = {}
        for player, (x_min, x_max, y_min, y_max) in REGIONS.items():
            self.positions[player] = (
                round(random.uniform(x_min, x_max), 1),
                round(random.uniform(y_min, y_max), 1))

    @property
    def rival(self):
        return 2 if self.current == 1 else 1

    @property
    def winner(self):
        return self.current if self.health[self.rival] == 0 else None

    def is_usable(self, shot):
        """Una función solo sirve si sale de la posición actual."""
        return shot["points"][0] == self.positions[self.current]

    def usable_functions(self):
        return [s for s in self.histories[self.current] if self.is_usable(s)]

    def apply_hit(self):
        self.health[self.rival] = max(0, self.health[self.rival] - DAMAGE)

    def end_turn(self):
        self.current = self.rival