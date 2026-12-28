import math
import sys
import pygame

from settings import *
from map_loader import GameMap
from map_data import LEVELS
from player import Player
from enemy import Enemy
from renderer import Renderer

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Wolfenstein-Style Pygame Project")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.delta_time = 1 / FPS
        self.renderer = Renderer()
        self.level = 0
        self.game_map = GameMap(LEVELS[self.level])
        self.player = Player(*self.game_map.player_spawn)
        self.enemies = [Enemy(x, y) for x, y in self.game_map.enemy_spawns]
        self.pickups = list(self.game_map.pickups)
        self.running = True
        self.show_minimap = True
        self.weapon_cooldown = 0.0
        self.shot_cooldown_time = SHOT_COOLDOWN
        self.message = "Clear the enemies and reach the exit"

        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)
        pygame.mouse.get_rel()

    def is_wall(self, x, y):
        mx, my = self.game_map.world_to_map(x, y)
        return self.game_map.is_blocked(mx, my)

    def raycast_has_line_of_sight(self, x1, y1, x2, y2):
        dx = x2 - x1
        dy = y2 - y1
        distance = math.hypot(dx, dy)
        if distance == 0:
            return True

        steps = int(distance / 10)
        for i in range(1, steps):
            t = i / max(steps, 1)
            x = x1 + dx * t
            y = y1 + dy * t
            if self.is_wall(x, y):
                return False
        return True

    def update(self):
        dt = self.delta_time
        self.weapon_cooldown = max(0.0, self.weapon_cooldown - dt)
        self.player.movement(self, dt)

        for enemy in self.enemies:
            enemy.update(self, dt)

        self.handle_pickups()
        if self.player.health > 0 and self.handle_exit():
            return

        if self.player.health <= 0:
            self.message = "You died - press R to restart"
        elif all(not e.alive for e in self.enemies):
            self.message = "Area clear - go to the blue exit"
        else:
            self.message = "Clear the enemies and reach the exit"

    def handle_pickups(self):
        for pickup in self.pickups:
            if not pickup["alive"]:
                continue
            px, py = pickup["pos"]
            wx = px * TILE
            wy = py * TILE
            if math.hypot(wx - self.player.x, wy - self.player.y) < 28:
                pickup["alive"] = False
                if pickup["type"] == "health":
                    self.player.health = min(PLAYER_MAX_HEALTH, self.player.health + 30)
                elif pickup["type"] == "ammo":
                    self.player.ammo = min(PLAYER_MAX_AMMO, self.player.ammo + 10)

    def handle_exit(self):
        if self.game_map.exit_pos and all(not e.alive for e in self.enemies):
            ex, ey = self.game_map.exit_pos
            if math.hypot(ex - self.player.x, ey - self.player.y) < 32:
                if self.level + 1 < len(LEVELS):
                    self.load_level(self.level + 1, preserve=True)
                else:
                    self.player.victory = True
                    self.message = "Victory - press R to restart"
                return True
        return False

    def draw_world(self):
        self.renderer.draw_background(self.screen)
        wall_distances = self.renderer.cast_rays(self.screen, self.player, self.game_map)
        self.renderer.draw_sprites(self.screen, self.player, self.enemies, wall_distances)
        alive_pickups = [p for p in self.pickups if p["alive"]]
        self.renderer.draw_sprites(self.screen, self.player, alive_pickups, wall_distances)
        enemy_count = sum(1 for e in self.enemies if e.alive)
        self.renderer.draw_hud(self.screen, self.player, enemy_count, self.message, self.level + 1, len(LEVELS))
        if self.show_minimap:
            self.renderer.draw_minimap(self.screen, self)

    def load_level(self, index, preserve=False):
        previous = self.player
        self.level = index
        self.game_map = GameMap(LEVELS[index])
        self.player = Player(*self.game_map.player_spawn)
        if preserve:
            self.player.health = previous.health
            self.player.ammo = max(12, previous.ammo)
            self.player.kills = previous.kills
        self.enemies = [Enemy(x, y) for x, y in self.game_map.enemy_spawns]
        self.pickups = list(self.game_map.pickups)
        self.weapon_cooldown = 0.0
        self.message = "Clear the enemies and reach the exit"
        pygame.mouse.get_rel()

    def restart(self):
        self.load_level(0)

    def run(self):
        while self.running:
            self.delta_time = min(self.clock.tick(FPS) / 1000.0, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    elif event.key == pygame.K_SPACE and self.player.health > 0 and not self.player.victory:
                        self.player.shoot(self)
                    elif event.key == pygame.K_TAB:
                        self.show_minimap = not self.show_minimap
                    elif event.key == pygame.K_r and (self.player.health <= 0 or self.player.victory):
                        self.restart()

            if self.player.health > 0 and not self.player.victory:
                self.update()

            self.draw_world()
            pygame.display.flip()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    Game().run()
