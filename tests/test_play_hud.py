import unittest
from main import MapGame
from reward_chest import RewardChest
from Ui.HUD.play import SHIFT_CENTER


class PlayHUDTests(unittest.TestCase):
    def test_both_ability_rewards_arrive_at_equipped_slot(self):
        for name in ('enlarge','blink'):
            g=MapGame()
            c=RewardChest('ability',(name,),100,selected=0)
            g.gear.chest_open=c
            self.assertTrue(c.claim(g))
            g.gear.presentation.take(c,g,(600,460))
            self.assertEqual(g.gear.presentation.target,SHIFT_CENTER)
            self.assertEqual(g.abilities.equipped,name)
