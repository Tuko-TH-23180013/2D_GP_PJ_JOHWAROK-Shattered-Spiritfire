import unittest
from player import Player
from attack import Attack, AIR_ATTACK
from air_attack_visual import enabled,frame,geometry,source_rect,ATLAS
from basic_combo_visual import effect


class AirAttackVisualTests(unittest.TestCase):
    def test_phase_frames_and_effect_follow_actual_attack_without_mutating(self):
        p=Player(300,300)
        p.attack=Attack(p,AIR_ATTACK,airborne=True)
        for age,index in ((0,0),(.04,1),(.08,2),(.10,3),(.15,4),(.19,5),(.22,6),(.30,7),(.38,8)):
            p.attack.elapsed=age
            self.assertTrue(enabled(p))
            self.assertEqual(frame(p.attack),index)
            for facing in (-1,1):
                p.attack.facing=facing
                before=vars(p.attack).copy()
                geometry(p)
                cue=effect(p)
                if p.attack.phase=='ACTIVE':
                    self.assertEqual(cue.bounds,p.attack.bounds)
                self.assertEqual(vars(p.attack),before)
        p.attack.elapsed=.43
        self.assertFalse(enabled(p))
        self.assertIsNone(effect(p))

    def test_landing_keeps_air_attack_visual_and_giant_is_excluded(self):
        p=Player()
        p.attack=Attack(p,AIR_ATTACK,airborne=True)
        p.grounded=True
        self.assertTrue(enabled(p))
        p.weapon='giant'
        self.assertFalse(enabled(p))
        p.weapon='basic'
        p.hp=0
        self.assertFalse(enabled(p))

    def test_atlas_cells_and_scaled_mirrored_pivots(self):
        p=Player()
        p.attack=Attack(p,AIR_ATTACK,airborne=True)
        for index in range(9):
            x,y,w,h=source_rect(index)
            self.assertGreaterEqual(min(x,y),0)
            self.assertLessEqual(x+w,ATLAS['size'][0])
            self.assertLessEqual(y+h,ATLAS['size'][1])
        right=geometry(p)
        p.attack.facing=-1
        left=geometry(p)
        self.assertAlmostEqual((right[0]+left[0])/2,p.x+p.width/2)
