import math
from settings import TILE, ENEMY_SPEED, ENEMY_DAMAGE, ENEMY_ATTACK_DISTANCE, ENEMY_AGGRO_DISTANCE, ENEMY_HEALTH

class Enemy:
    def __init__(self, x, y):
        self.x = x * TILE
        self.y = y * TILE
        self.health = ENEMY_HEALTH
        self.alive = True
        self.attack_timer = 0.0

    @property
    def pos(self):
        return self.x, self.y

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.alive = False

    def update(self, game, dt):
        if not self.alive:
            return

        px, py = game.player.pos
        dx = px - self.x
        dy = py - self.y
        dist = math.hypot(dx, dy)

        self.attack_timer = max(0.0, self.attack_timer - dt)

        if dist < ENEMY_ATTACK_DISTANCE:
            if self.attack_timer <= 0:
                game.player.take_damage(ENEMY_DAMAGE)
                self.attack_timer = 0.8
            return

        if dist < ENEMY_AGGRO_DISTANCE and game.raycast_has_line_of_sight(self.x, self.y, px, py):
            if dist > 1:
                vx = dx / dist
                vy = dy / dist
                step = ENEMY_SPEED * dt
                next_x = self.x + vx * step
                next_y = self.y + vy * step

                if not game.is_wall(next_x, self.y):
                    self.x = next_x
                if not game.is_wall(self.x, next_y):
                    self.y = next_y
