from settings import TILE
from map_data import WORLD_MAP

class GameMap:
    def __init__(self):
        self.grid = []
        self.walls = {}
        self.doors = set()
        self.enemy_spawns = []
        self.pickups = []
        self.player_spawn = (1.5 * TILE, 1.5 * TILE)
        self.exit_pos = None
        self.width = 0
        self.height = 0
        self.parse()

    def parse(self):
        self.height = len(WORLD_MAP)
        self.width = len(WORLD_MAP[0]) if self.height else 0

        for row, line in enumerate(WORLD_MAP):
            grid_row = []
            for col, char in enumerate(line):
                world_pos = (col * TILE, row * TILE)
                grid_row.append(char)

                if char == '#':
                    self.walls[(col, row)] = 1
                elif char == 'D':
                    self.walls[(col, row)] = 2
                    self.doors.add((col, row))
                elif char == 'E':
                    self.enemy_spawns.append((col + 0.5, row + 0.5))
                elif char == 'H':
                    self.pickups.append({"type": "health", "pos": (col + 0.5, row + 0.5), "alive": True})
                elif char == 'A':
                    self.pickups.append({"type": "ammo", "pos": (col + 0.5, row + 0.5), "alive": True})
                elif char == 'P':
                    self.player_spawn = ((col + 0.5) * TILE, (row + 0.5) * TILE)
                elif char == 'X':
                    self.exit_pos = ((col + 0.5) * TILE, (row + 0.5) * TILE)
            self.grid.append(grid_row)

    def in_bounds(self, mx, my):
        return 0 <= my < self.height and 0 <= mx < self.width

    def get_cell(self, mx, my):
        if self.in_bounds(mx, my):
            return self.grid[my][mx]
        return '#'

    def is_blocked(self, mx, my):
        return self.get_cell(mx, my) in ('#', 'D')

    def open_nearby_doors(self, player_x, player_y, open_distance):
        for (mx, my) in list(self.doors):
            cx = (mx + 0.5) * TILE
            cy = (my + 0.5) * TILE
            dx = cx - player_x
            dy = cy - player_y
            if (dx * dx + dy * dy) ** 0.5 < open_distance:
                self.grid[my][mx] = '.'
                self.walls.pop((mx, my), None)
                self.doors.discard((mx, my))

    def world_to_map(self, x, y):
        return int(x // TILE), int(y // TILE)
