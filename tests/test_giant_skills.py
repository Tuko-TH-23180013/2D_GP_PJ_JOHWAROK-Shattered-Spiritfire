import unittest
from player import Player
from world import World,Rect
from combat_system import CombatSystem
from training_dummy import TrainingDummy
import giant_skill_settings as cfg


class GiantSkillsTests(unittest.TestCase):
    def test_thrust_single_hit_direction_lock_and_cooldown(self):
        w=World([Rect(0,0,1000,100)])
        p=Player(100,100,'giant');p.grounded=True
        d=TrainingDummy();d.x=170;d.y=100
        c=CombatSystem(w)
        self.assertTrue(p.skills.start_a(p))
        self.assertFalse(p.start_dash())
        for _ in range(240):
            p.update(1/240,-1,False,w)
            c.begin_frame()
            if p.attack:c.resolve([p.attack],[d])
        self.assertEqual(d.hp,200-cfg.A_HIT.damage)
        self.assertFalse(p.skills.busy)
        self.assertGreater(p.skills.giant_a_cooldown,0)
        self.assertEqual(p.skills.a_cooldown,0)

    def test_thrust_air_gravity_and_wall_block(self):
        w=World([Rect(0,0,1000,100),Rect(150,100,170,500)])
        p=Player(100,250,'giant')
        d=TrainingDummy();d.x=180;d.y=230
        c=CombatSystem(w);p.skills.start_a(p)
        for _ in range(80):
            p.update(1/240,0,False,w)
            c.begin_frame()
            if p.attack:c.resolve([p.attack],[d])
        self.assertLess(p.y,250)
        self.assertEqual(d.hp,200)
