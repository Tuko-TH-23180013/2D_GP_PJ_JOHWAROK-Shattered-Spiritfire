import unittest
from player import Player
from world import World,Rect
from combat_system import CombatSystem
from training_dummy import TrainingDummy
import giant_skill_settings as cfg


class GiantSkillsTests(unittest.TestCase):
    def test_s_fps_distance_and_enlarge_bounds(self):
        positions=[]
        for fps in (30,60,144):
            p=Player(200,100,'giant');p.grounded=True
            w=World([Rect(0,0,1000,100)])
            p.skills.start_s(p)
            for _ in range(fps*2):p.update(1/fps,0,False,w)
            positions.append(p.x)
        self.assertLess(max(positions)-min(positions),3)
        from giant_slam import LandingAttack
        p.abilities.giant_remaining=3;p.refresh_stats()
        a=LandingAttack(p)
        self.assertAlmostEqual(a.bounds.right-a.bounds.left,2*cfg.S_HIT.reach*p.body_scale)

    def test_s_leaps_and_hits_both_sides_once_only_on_landing(self):
        w=World([Rect(0,0,1000,100)])
        p=Player(200,100,'giant');p.grounded=True
        self.assertTrue(p.skills.start_s(p))
        c=CombatSystem(w);targets=[]
        landed_attack=None;max_y=p.y
        for _ in range(400):
            p.update(1/240,0,False,w);max_y=max(max_y,p.y)
            if p.skills.kind=='giant_slam_fall':self.assertIsNone(p.attack)
            if p.attack and landed_attack is None:
                landed_attack=p.attack
                for x in (p.x-60,p.x+80):
                    d=TrainingDummy();d.x=x;d.y=100;targets.append(d)
            c.begin_frame()
            if p.attack:c.resolve([p.attack],targets)
        self.assertGreater(max_y,130)
        self.assertGreater(p.x,200)
        self.assertLess(p.x-200,cfg.S_FORWARD_SPEED*cfg.S_FORWARD_TIME+2)
        self.assertEqual([d.hp for d in targets],[200-landed_attack.data.damage]*2)
        self.assertFalse(p.skills.busy)

    def test_air_first_oneway_platform_and_no_second_jump(self):
        w=World([Rect(0,0,1000,100),Rect(0,250,1000,270,True)])
        p=Player(200,400,'giant');p.vy=-20
        p.skills.start_s(p)
        for _ in range(240):
            p.update(1/240,0,True,w)
            if p.attack:break
        self.assertIsNotNone(p.attack)
        self.assertEqual(p.attack.ground,270)
        self.assertLess(p.x-200,120)

    def test_s_walls_ceiling_void_and_lifecycle(self):
        w=World([Rect(0,0,1000,100),Rect(260,100,280,500),Rect(0,185,1000,205)])
        p=Player(200,100,'giant');p.grounded=True;p.skills.start_s(p)
        for _ in range(300):p.update(1/240,0,False,w)
        self.assertLessEqual(p.x+p.width,260)
        self.assertFalse(p.skills.busy)
        p=Player(100,500,'giant');p.skills.start_s(p)
        for _ in range(700):p.update(1/240,0,False,World([]))
        self.assertFalse(p.skills.busy)
        self.assertIsNone(p.attack)
        from main import MapGame
        g=MapGame();g.player.weapon='giant';g.player.skills.start_s(g.player)
        g.enter_room(4,weapon='giant')
        self.assertFalse(g.player.skills.busy)
        self.assertEqual(g.player.skills.giant_s_cooldown,cfg.S_COOLDOWN)
        g.restart();self.assertEqual(g.player.skills.giant_s_cooldown,0)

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
