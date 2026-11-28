import unittest
from player import Player
from attack import Attack, BASIC_COMBO
from basic_combo_visual import ATLAS, effect, source_rect, hero_geometry, frame_index


class BasicComboVisualTests(unittest.TestCase):
    def test_frames_within_atlas(self):
        for name, sheet in ATLAS.items():
            self.assertEqual(len(sheet['frames']), 9)
            for index in range(9):
                x,y,w,h = source_rect(name,index,True)
                self.assertGreater(w,0)
                self.assertGreater(h,0)
                self.assertGreaterEqual(min(x,y),0)
                self.assertLessEqual(x+w,sheet['size'][0])
                self.assertLessEqual(y+h,sheet['size'][1])

    def test_phases_effect_bounds_and_no_combat_mutation(self):
        player = Player()
        for index,data in enumerate(BASIC_COMBO):
            player.attack = Attack(player,data,combo_index=index)
            self.assertIsNone(effect(player))
            self.assertEqual(frame_index(player.attack),index*3)
            player.attack.elapsed = data.startup + .01
            before = vars(player.attack).copy()
            for facing in (-1,1):
                player.attack.facing = facing
                cue = effect(player)
                self.assertEqual(cue.bounds,player.attack.bounds)
                self.assertEqual(frame_index(player.attack),index*3+1)
                hero_geometry(player)
            self.assertEqual(player.attack.elapsed,before['elapsed'])
            self.assertEqual(player.attack.hit_targets,set())
            player.attack.elapsed = data.startup+data.active+.09
            self.assertIsNone(effect(player))
            self.assertEqual(frame_index(player.attack),index*3+2)
            player.attack.airborne = True
            self.assertIsNone(effect(player))
