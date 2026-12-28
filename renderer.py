import math
import pygame
from settings import (
    WIDTH, HEIGHT, HALF_HEIGHT, HALF_FOV, NUM_RAYS, DELTA_ANGLE,
    MAX_DEPTH, SCREEN_DIST, SCALE, TILE, MINIMAP_SCALE
)

class Renderer:
    def __init__(self):
        self.font = pygame.font.SysFont("consolas", 24, bold=True)
        self.small_font = pygame.font.SysFont("consolas", 16, bold=True)

    def draw_background(self, screen):
        pygame.draw.rect(screen, (25, 25, 40), (0, 0, WIDTH, HALF_HEIGHT))
        pygame.draw.rect(screen, (40, 35, 30), (0, HALF_HEIGHT, WIDTH, HALF_HEIGHT))

    def cast_rays(self, screen, player, game_map):
        ox, oy = player.pos
        xm, ym = player.map_pos()
        cur_angle = player.angle - HALF_FOV

        wall_distances = []

        for ray in range(NUM_RAYS):
            sin_a = math.sin(cur_angle)
            cos_a = math.cos(cur_angle)
            if abs(sin_a) < 1e-9:
                sin_a = math.copysign(1e-9, sin_a)
            if abs(cos_a) < 1e-9:
                cos_a = math.copysign(1e-9, cos_a)

            depth_h = float("inf")
            texture_h = 1

            y_hor, dy = (ym + 1, 1) if sin_a > 0 else (ym - 1e-6, -1)
            depth = (y_hor - oy / TILE) / sin_a if sin_a else float("inf")
            x_hor = ox / TILE + depth * cos_a

            delta_depth = dy / sin_a if sin_a else float("inf")
            dx = delta_depth * cos_a

            for _ in range(MAX_DEPTH * 2):
                tile_hor = int(x_hor), int(y_hor)
                if tile_hor in game_map.walls:
                    depth_h = depth
                    texture_h = game_map.walls[tile_hor]
                    break
                x_hor += dx
                y_hor += dy
                depth += delta_depth

            depth_v = float("inf")
            texture_v = 1

            x_vert, dxv = (xm + 1, 1) if cos_a > 0 else (xm - 1e-6, -1)
            depth = (x_vert - ox / TILE) / cos_a if cos_a else float("inf")
            y_vert = oy / TILE + depth * sin_a

            delta_depth = dxv / cos_a if cos_a else float("inf")
            dyv = delta_depth * sin_a

            for _ in range(MAX_DEPTH * 2):
                tile_vert = int(x_vert), int(y_vert)
                if tile_vert in game_map.walls:
                    depth_v = depth
                    texture_v = game_map.walls[tile_vert]
                    break
                x_vert += dxv
                y_vert += dyv
                depth += delta_depth

            if depth_v < depth_h:
                depth = depth_v
                texture_id = texture_v
                offset = y_vert % 1
                shade = 0.82
            else:
                depth = depth_h
                texture_id = texture_h
                offset = x_hor % 1
                shade = 1.0

            depth *= TILE
            depth *= math.cos(player.angle - cur_angle)
            depth = max(depth, 0.0001)

            proj_height = min(int(SCREEN_DIST * TILE / depth), HEIGHT * 2)
            texture_column = self.make_texture_column(texture_id, offset, proj_height, shade)
            screen.blit(texture_column, (ray * SCALE, HALF_HEIGHT - proj_height // 2))
            wall_distances.append(depth)
            cur_angle += DELTA_ANGLE

        return wall_distances

    def make_texture_column(self, texture_id, offset, proj_height, shade):
        surf = pygame.Surface((SCALE, proj_height))
        surf.fill((0, 0, 0))

        base = (110, 110, 140) if texture_id == 1 else (140, 110, 70)

        for y in range(proj_height):
            t = y / max(proj_height - 1, 1)
            mortar = 1 if int(t * 8) % 4 == 0 else 0
            stripe = 1 if int(offset * 8) % 4 == 0 else 0
            bump = 24 if mortar or stripe else 0
            r = max(0, min(255, int((base[0] + bump - t * 25) * shade)))
            g = max(0, min(255, int((base[1] + bump - t * 25) * shade)))
            b = max(0, min(255, int((base[2] + bump - t * 25) * shade)))
            pygame.draw.line(surf, (r, g, b), (0, y), (SCALE, y))
        return surf

    def _get_object_position(self, obj):
        if isinstance(obj, dict):
            px, py = obj["pos"]
            return px * TILE, py * TILE
        return obj.x, obj.y

    def draw_sprites(self, screen, player, objects, wall_distances):
        ordered = []
        for obj in objects:
            if isinstance(obj, dict):
                if not obj.get("alive", True):
                    continue
            else:
                if not getattr(obj, "alive", True):
                    continue

            obj_x, obj_y = self._get_object_position(obj)
            dx = obj_x - player.x
            dy = obj_y - player.y
            dist = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            gamma = (theta - player.angle + math.pi) % (math.tau) - math.pi

            if -1.2 < gamma < 1.2 and dist > 10:
                ordered.append((dist, gamma, obj))

        ordered.sort(reverse=True, key=lambda item: item[0])

        for dist, gamma, obj in ordered:
            proj = max(18, int(42000 / max(dist, 1)))
            screen_x = int((gamma + HALF_FOV) / (2 * HALF_FOV) * WIDTH)
            half = proj // 2
            ray_idx = min(len(wall_distances) - 1, max(0, screen_x // SCALE))

            if dist < wall_distances[ray_idx] + 20:
                sprite = self.make_enemy_sprite(proj) if obj.__class__.__name__ == "Enemy" else self.make_pickup_sprite(obj, proj)
                screen.blit(sprite, (screen_x - half, HALF_HEIGHT - half))

    def make_enemy_sprite(self, size):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(surf, (150, 30, 30), (size // 2, size // 2), size // 3)
        pygame.draw.circle(surf, (220, 220, 220), (size // 2 - size // 10, size // 2 - size // 14), size // 16)
        pygame.draw.circle(surf, (220, 220, 220), (size // 2 + size // 10, size // 2 - size // 14), size // 16)
        return surf

    def make_pickup_sprite(self, pickup, size):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        color = (40, 170, 60) if pickup["type"] == "health" else (200, 180, 40)
        pygame.draw.rect(surf, color, (size * 0.25, size * 0.25, size * 0.5, size * 0.5), border_radius=max(2, size // 10))
        return surf

    def draw_hud(self, screen, player, enemy_count, message="", level=1, total=1):
        health_text = self.font.render(f"HP: {player.health}", True, (255, 255, 255))
        ammo_text = self.font.render(f"AMMO: {player.ammo}", True, (255, 220, 120))
        enemy_text = self.small_font.render(f"ENEMIES: {enemy_count}", True, (220, 220, 220))
        screen.blit(health_text, (20, 20))
        screen.blit(ammo_text, (20, 50))
        screen.blit(enemy_text, (20, 82))
        level_text = self.small_font.render(f"LEVEL {level}/{total}  |  KILLS: {player.kills}", True, (220, 220, 220))
        screen.blit(level_text, (20, 106))

        cross_x = WIDTH // 2
        cross_y = HEIGHT // 2
        pygame.draw.line(screen, (255, 255, 255), (cross_x - 8, cross_y), (cross_x + 8, cross_y), 2)
        pygame.draw.line(screen, (255, 255, 255), (cross_x, cross_y - 8), (cross_x, cross_y + 8), 2)

        if message:
            msg = self.font.render(message, True, (255, 255, 255))
            screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, 18))

    def draw_minimap(self, screen, game):
        scale = MINIMAP_SCALE
        pad = 12
        mini_w = int(game.game_map.width * TILE * scale)
        mini_h = int(game.game_map.height * TILE * scale)
        bg = pygame.Surface((mini_w, mini_h), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 140))

        for y, row in enumerate(game.game_map.grid):
            for x, cell in enumerate(row):
                rx = int(x * TILE * scale)
                ry = int(y * TILE * scale)
                rw = int(TILE * scale)
                rh = int(TILE * scale)
                if cell == '#':
                    pygame.draw.rect(bg, (120, 120, 150), (rx, ry, rw, rh))
                elif cell == 'D':
                    pygame.draw.rect(bg, (140, 110, 70), (rx, ry, rw, rh))
                elif cell == 'X':
                    pygame.draw.rect(bg, (60, 120, 200), (rx, ry, rw, rh))

        for enemy in game.enemies:
            if enemy.alive:
                ex = int(enemy.x * scale)
                ey = int(enemy.y * scale)
                pygame.draw.circle(bg, (220, 60, 60), (ex, ey), 4)

        for pickup in game.pickups:
            if pickup["alive"]:
                px = int(pickup["pos"][0] * TILE * scale)
                py = int(pickup["pos"][1] * TILE * scale)
                pygame.draw.circle(bg, (80, 220, 80) if pickup["type"] == "health" else (220, 200, 80), (px, py), 3)

        px = int(game.player.x * scale)
        py = int(game.player.y * scale)
        pygame.draw.circle(bg, (255, 255, 255), (px, py), 5)

        lx = int(px + math.cos(game.player.angle) * 18)
        ly = int(py + math.sin(game.player.angle) * 18)
        pygame.draw.line(bg, (255, 255, 255), (px, py), (lx, ly), 2)

        screen.blit(bg, (pad, screen.get_height() - mini_h - pad))