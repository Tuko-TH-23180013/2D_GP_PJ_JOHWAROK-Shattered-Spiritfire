import unittest
import sdl2
from main import MapGame

class AbilityEffectTests(unittest.TestCase):
    def test_blink_effect_uses_clipped_destination_and_failed_cast_emits_nothing(self):
        from world import World,Rect
        from player import Player
        p=Player(100,100)
        a=p.abilities
        a.owned.add('blink')
        a.equip('blink')
        world=World([Rect(200,0,230,500)])
        self.assertTrue(a.use(p,world,(1,0)))
        self.assertEqual(a.effects[0].start,(118,100))
        self.assertEqual(a.effects[0].end,(200-p.width/2,100))
        a.cooldowns['blink']=0
        self.assertFalse(a.use(p,world,(1,0)))
        self.assertEqual(len(a.effects),1)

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
        g.enter_room(2)
        self.assertFalse(g.abilities.effects)
