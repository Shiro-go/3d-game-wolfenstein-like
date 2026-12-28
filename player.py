import math
import pygame
from settings import (
    TILE, PLAYER_SPEED, ROT_SPEED, PLAYER_SIZE, PLAYER_MAX_HEALTH,
    PLAYER_MAX_AMMO, MOUSE_SENSITIVITY, DOOR_OPEN_DISTANCE
)

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.angle = 0.0
        self.health = PLAYER_MAX_HEALTH
        self.ammo = 12
        self.kills = 0
        self.victory = False

    @property
    def pos(self):
        return self.x, self.y

    def map_pos(self):
        return int(self.x // TILE), int(self.y // TILE)

    def movement(self, game, dt):
        keys = pygame.key.get_pressed()
        sin_a = math.sin(self.angle)
        cos_a = math.cos(self.angle)

        speed = PLAYER_SPEED * dt
        dx = 0.0
        dy = 0.0

        if keys[pygame.K_w]:
            dx += cos_a * speed
            dy += sin_a * speed
        if keys[pygame.K_s]:
            dx -= cos_a * speed
            dy -= sin_a * speed
        if keys[pygame.K_a]:
            dx += sin_a * speed
            dy -= cos_a * speed
        if keys[pygame.K_d]:
            dx -= sin_a * speed
            dy += cos_a * speed

        if keys[pygame.K_LEFT]:
            self.angle -= ROT_SPEED * dt
        if keys[pygame.K_RIGHT]:
            self.angle += ROT_SPEED * dt

        mx, _ = pygame.mouse.get_rel()
        self.angle += mx * MOUSE_SENSITIVITY

        length = math.hypot(dx, dy)
        if length > speed > 0:
            dx *= speed / length
            dy *= speed / length
        self.check_wall_collision(game, dx, dy)
        self.angle %= math.tau
        game.game_map.open_nearby_doors(self.x, self.y, DOOR_OPEN_DISTANCE)

    def check_wall_collision(self, game, dx, dy):
        def clear(x, y):
            return all(not game.is_wall(x + sx * PLAYER_SIZE, y + sy * PLAYER_SIZE)
                       for sx in (-1, 1) for sy in (-1, 1))

        if dx and clear(self.x + dx, self.y):
            self.x += dx
        if dy and clear(self.x, self.y + dy):
            self.y += dy

    def shoot(self, game):
        if self.ammo <= 0 or game.weapon_cooldown > 0:
            return
        self.ammo -= 1
        game.weapon_cooldown = game.shot_cooldown_time

        best_enemy = None
        best_dist = float("inf")

        for enemy in game.enemies:
            if not enemy.alive:
                continue
            dx = enemy.x - self.x
            dy = enemy.y - self.y
            dist = math.hypot(dx, dy)
            angle_to_enemy = math.atan2(dy, dx)
            rel = (angle_to_enemy - self.angle + math.pi) % (math.tau) - math.pi

            if abs(rel) < 0.12:
                if game.raycast_has_line_of_sight(self.x, self.y, enemy.x, enemy.y):
                    if dist < best_dist:
                        best_dist = dist
                        best_enemy = enemy

        if best_enemy:
            best_enemy.take_damage(25)
            if not best_enemy.alive:
                self.kills += 1

    def take_damage(self, amount):
        self.health = max(0, self.health - amount)
