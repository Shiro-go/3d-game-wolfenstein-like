from settings import TILE
from map_data import WORLD_MAP

class GameMap:
    def __init__(self, world_map=WORLD_MAP):
        self.grid = []
        self.walls = {}
        self.doors = set()
        self.enemy_spawns = []
        self.pickups = []
        self.player_spawn = (1.5 * TILE, 1.5 * TILE)
        self.exit_pos = None
        self.width = 0
        self.height = 0
        self.parse(world_map)

    def parse(self, world_map):
        if not world_map or not world_map[0] or any(len(row) != len(world_map[0]) for row in world_map):
            raise ValueError('Map must be nonempty and rectangular')
        self.height = len(world_map)
        self.width = len(world_map[0])

        for row, line in enumerate(world_map):
            grid_row = []
            for col, char in enumerate(line):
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
