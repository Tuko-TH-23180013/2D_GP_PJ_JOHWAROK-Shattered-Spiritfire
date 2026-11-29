import unittest
import sdl2
from main import MapGame
from Ui.HUD.minimap import chest_markers


class ChestMarkerTests(unittest.TestCase):
    def test_spawn_open_cancel_and_new_room(self):
        g=MapGame()
        self.assertEqual(chest_markers(g),[])
        for enemy in g.enemies:
            enemy.hp=0;enemy.on_combat_hit()
        for _ in range(120):g.update(1/60)
        self.assertEqual(len(g.gear.chests),2)
        self.assertEqual(len(chest_markers(g)),2)
        chest=g.gear.chests[0]
        g.player.x,g.player.y=chest.x,chest.y
        g.inputs.pressed={sdl2.SDLK_f}
        g.update(.016)
        self.assertTrue(chest.opened)
        self.assertFalse(chest.claimed)
        self.assertEqual(len(chest_markers(g)),1)
        g.inputs.pressed={sdl2.SDLK_TAB};g.update(.016)
        self.assertIsNone(g.gear.chest_open)
        self.assertEqual(len(chest_markers(g)),1)
        g.inputs.pressed={sdl2.SDLK_f};g.update(.016)
        self.assertIs(g.gear.chest_open,chest)
        self.assertEqual(len(chest_markers(g)),1)
        g.enter_room(1)
        self.assertEqual(chest_markers(g),[])
