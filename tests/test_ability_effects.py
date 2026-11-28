import unittest
import sdl2
from main import MapGame

class AbilityEffectTests(unittest.TestCase):
    def test_success_only_pause_expiry_and_room_reset(self):
        g=MapGame()
        g.abilities.owned.add('enlarge')
        g.abilities.equip('enlarge')
        self.assertTrue(g.abilities.use(g.player,g.world))
        self.assertFalse(g.abilities.use(g.player,g.world))
        self.assertEqual(len(g.abilities.effects),1)
        e=g.abilities.effects[0]
        g.inputs.pressed={sdl2.SDLK_TAB}
        g.update(1)
        g.inputs.pressed.clear()
        g.update(1)
        self.assertEqual(e.age,0)
        g.gear.open=False
        g.abilities.update(1)
        self.assertFalse(g.abilities.effects)
        g.abilities.effects.append(e)
        g.enter_room(1)
        self.assertFalse(g.abilities.effects)
