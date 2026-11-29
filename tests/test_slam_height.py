import unittest
from player import Player
from giant_slam import LandingAttack
from world import World,Rect
import giant_skill_settings as cfg


class SlamHeightTests(unittest.TestCase):
    def test_linear_cap_and_no_shared_data_mutation(self):
        p=Player(100,100,'giant')
        self.assertEqual([LandingAttack(p,d).data.damage for d in (-20,0,100,500,2000)],
                         [50,50,60,100,100])
        self.assertEqual(cfg.S_HIT.damage,50)
        self.assertEqual(LandingAttack(p).data.damage,50)

    def test_landing_platform_uses_actual_height_not_floor(self):
        p=Player(100,500,'giant');p.skills.start_s(p)
        w=World([Rect(0,0,1000,100),Rect(0,290,1000,300,True)])
        for _ in range(400):
            p.update(1/240,0,False,w)
            if p.attack:break
        self.assertAlmostEqual(p.attack.fall_distance,200)
        self.assertEqual(p.attack.data.damage,70)

    def test_ground_hop_and_new_cast_reset(self):
        p=Player(100,100,'giant');p.grounded=True;p.skills.start_s(p)
        w=World([Rect(0,0,1000,100)])
        for _ in range(400):
            p.update(1/240,0,False,w)
            if p.attack:break
        self.assertGreater(p.attack.data.damage,50)
        self.assertLess(p.attack.data.damage,70)
        p.skills.cancel(p);p.skills.giant_s_cooldown=0;p.y=120;p.grounded=False
        p.skills.start_s(p)
        self.assertEqual(p.skills.slam_peak_y,120)
