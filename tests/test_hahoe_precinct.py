import unittest
import sdl2
from main import MapGame
from map_route import ROOMS


class PrecinctTests(unittest.TestCase):
    def test_empty_passage_no_rewards_no_new_revive(self):
        g=MapGame();g.enter_room(4);g.revive_available=False;g.enter_room(5)
        for _ in range(20):g.update(.02)
        self.assertEqual(g.stage.category,'passage')
        self.assertFalse(g.enemies or g.boss or g.gear.chests)
        self.assertEqual(g.saved_room,4);self.assertFalse(g.revive_available)
        self.assertTrue(g.portal_open)

    def test_f_opens_then_moves_once_preserving_build(self):
        g=MapGame();g.enter_room(5,hp=65,weapon='giant')
        g.player.x=g.stage.boss_entrance.left+10;g.player.y=100;g.player.grounded=True
        g.inputs.pressed={sdl2.SDLK_f};g.update(.02)
        self.assertEqual(g.room_index,5);self.assertTrue(g.gate_opening.opening)
        g.update(.5);self.assertEqual(g.room_index,5)
        g.update(.9);self.assertEqual(g.room_index,6)
        self.assertEqual((g.player.hp,g.player.weapon),(65,'giant'))
        self.assertFalse(g.inputs.pressed or g.inputs.held)

    def test_escape_pauses_door_opening(self):
        g=MapGame();g.enter_room(5);g.gate_opening.opening=True
        g.inputs.pressed={sdl2.SDLK_ESCAPE};g.update(.1)
        self.assertEqual(g.gate_opening.age,0)
