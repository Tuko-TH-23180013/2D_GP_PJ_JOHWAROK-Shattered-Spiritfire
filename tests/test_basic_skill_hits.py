import unittest
from player import Player
from monsters import Monster
from combat_system import CombatSystem
from world import World,Rect


class BasicSkillHitTests(unittest.TestCase):
    def test_flurry_each_hit_records_but_normal_attack_does_not(self):
        p=Player(100,100);p.grounded=True
        t=Monster('jangseung',165,100);t.hp=1000
        c=CombatSystem();p.skills.start_a(p)
        for _ in range(5):
            p.attack.elapsed=p.attack.data.startup
            c.begin_frame();c.resolve([p.attack],[t]);c.resolve([p.attack],[t])
            if p.skills.hit_index<4:
                p.skills.hit_index+=1;p.skills.next_hit(p)
        self.assertEqual(len(p.skills.feedback.basic_hits),5)
        self.assertEqual(p.skills.feedback.stop,0)
        self.assertFalse(p.skills.feedback.hits)
        p.skills.cancel(p);p.start_attack();p.attack.elapsed=p.attack.data.startup
        c.begin_frame();c.resolve([p.attack],[t])
        self.assertFalse(p.skills.feedback.basic_hits)

    def test_rush_direction_wall_and_expiry(self):
        p=Player(200,100);p.facing=-1;p.skills.start_s(p);p.skills.release_s(p)
        t=Monster('jangseung',130,100);c=CombatSystem(World([Rect(170,100,180,300)]))
        c.resolve([p.attack],[t]);self.assertFalse(p.skills.feedback.basic_hits)
        c.world=World([]);c.resolve([p.attack],[t])
        self.assertEqual(p.skills.feedback.basic_hits[0][-2:],('rush',-1))
        p.skills.feedback.tick(.23)
        self.assertFalse(p.skills.feedback.basic_hits)
