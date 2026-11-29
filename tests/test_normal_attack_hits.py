import unittest
from player import Player
from monsters import Monster
from combat_system import CombatSystem
from world import World,Rect


class NormalHitTests(unittest.TestCase):
    def test_both_forms_ground_air_single_contact_and_expiry(self):
        for weapon in ('basic','giant'):
            for ground in (True,False):
                p=Player(100,100,weapon);p.grounded=ground;p.start_attack()
                p.attack.elapsed=p.attack.data.startup
                t=Monster('jangseung',150,100);c=CombatSystem()
                c.resolve([p.attack],[t]);c.begin_frame();c.resolve([p.attack],[t])
                f=p.skills.feedback
                self.assertEqual(len(f.normal_hits),1)
                self.assertEqual(f.normal_hits[0][0],t.x)
                self.assertEqual(f.stop,0);self.assertFalse(f.hits or f.basic_hits)
                f.tick(.13);self.assertFalse(f.normal_hits)

    def test_wall_miss_and_skill_exclusion(self):
        p=Player(100,100);p.grounded=True;p.start_attack();p.attack.elapsed=.11
        t=Monster('jangseung',170,100)
        c=CombatSystem(World([Rect(150,100,160,300)]))
        c.resolve([p.attack],[t]);self.assertFalse(p.skills.feedback.normal_hits)
        c.world=World([]);t.x=500;c.resolve([p.attack],[t])
        self.assertFalse(p.skills.feedback.normal_hits)
        p.attack=None;p.skills.start_a(p);p.attack.elapsed=.11;t.x=170
        c.resolve([p.attack],[t]);self.assertFalse(p.skills.feedback.normal_hits)
