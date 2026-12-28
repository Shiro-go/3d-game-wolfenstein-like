import unittest
from map_data import LEVELS
from map_loader import GameMap

class MapTests(unittest.TestCase):
    def test_levels(self):
        for level in LEVELS:
            with self.subTest(level=level):
                game_map = GameMap(level)
                self.assertEqual(sum(row.count("P") for row in level), 1)
                self.assertEqual(sum(row.count("X") for row in level), 1)
                self.assertIsNotNone(game_map.exit_pos)
                self.assertGreater(len(game_map.enemy_spawns), 0)
                self.assertTrue(all(c == "#" for c in level[0] + level[-1]))
                self.assertTrue(all(row[0] == row[-1] == "#" for row in level))
                self.assertTrue(game_map.is_blocked(-1, 0))
                self.assertFalse(game_map.is_blocked(*game_map.world_to_map(*game_map.player_spawn)))

    def test_invalid_map(self):
        for level in ([], ["#","##"]):
            with self.assertRaises(ValueError):
                GameMap(level)

if __name__ == "__main__":
    unittest.main()
