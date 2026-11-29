import unittest
from map_route import ROOMS
from player import Player
from main import MapGame
import sdl2


class EncounterLayoutTests(unittest.TestCase):
    def test_normal_rooms_have_safe_ordered_battle_sections(self):
        for room in ROOMS:
            if room.category != 'normal':
                continue
            self.assertGreaterEqual(room.height, 900)
            self.assertEqual(len(room.encounters), 2)
            self.assertEqual(room.spawns, tuple(s for z in room.encounters for s in z.spawns))
            self.assertEqual(len(room.create_enemies()), len(room.spawns))

    def test_traversal_platforms_are_reachable_and_allow_drop(self):
        for room in ROOMS:
            if room.category != 'normal':
                continue
            world = room.create_world()
            platform = next(p for p in room.platforms if p.left >= (1100 if room.art_theme=='workshop' else 1250) and p.top == 190)
            # Use the open outer end, away from the new inner gallery above it.
            x=platform.right-60 if room in (ROOMS[3],ROOMS[10]) else platform.left+20
            player = Player(x, 100)
            player.update(.01, 0, True, world)
            highest = player.y
            for step in range(120):
                player.update(.01, 0, step == 20, world)
                highest = max(highest, player.y)
            self.assertGreater(highest, platform.top)
            self.assertAlmostEqual(player.y, platform.top)
            player.update(.02, 0, True, world, down_held=True)
            for _ in range(100):
                player.update(.01, 0, False, world)
            self.assertAlmostEqual(player.y, 100)


class EncounterFlowTests(unittest.TestCase):
    def step(self, game, seconds):
        for _ in range(round(seconds * 60)):
            game.update(1 / 60)
            game.inputs.pressed.clear()

    def clear_active(self, game):
        for enemy in game.enemies:
            enemy.hp = 0
            enemy.on_combat_hit()
        self.step(game, 2)

    def test_no_barrier_and_all_monsters_present(self):
        game = MapGame()
        self.assertEqual(game.world.solids, game.stage.create_world().solids)
        self.assertEqual(len(game.enemies), len(game.stage.spawns))
        for y in (100, 700):
            p = Player(1050, y)
            p.update(.2, 1, False, game.world, dash_pressed=True)
            self.assertGreater(p.x, 1100)

    def test_stage_reward_waits_for_all_groups(self):
        game = MapGame()
        for enemy in game.encounters.groups[1]:
            enemy.hp = 0
            enemy.on_combat_hit()
        self.step(game, 2)
        self.assertEqual(game.encounters.cleared, {1})
        self.assertEqual(game.gear.rewarded, set())
        self.assertEqual(len(game.gear.chests), 0)
        self.clear_active(game)
        self.assertTrue(game.room_clear)
        self.assertEqual(game.gear.rewarded, {0})
        self.assertEqual(len(game.gear.chests), 2)
        self.step(game, .2)
        self.assertEqual(len(game.gear.chests), 2)

    def test_restart_restores_all_groups(self):
        game = MapGame()
        self.clear_active(game)
        game.restart()
        self.assertEqual(game.encounters.cleared, set())
        self.assertEqual(len(game.enemies), len(ROOMS[0].spawns))
        self.assertFalse(game.gear.chests)
