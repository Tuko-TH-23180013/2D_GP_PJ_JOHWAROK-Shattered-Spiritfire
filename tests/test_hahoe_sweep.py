import unittest
from demo_bosses import Hahoe
from player import Player
from world import World,Rect
from combat_system import CombatSystem
from attack_telegraph import attack_telegraph
from hahoe_visual import pose
from hahoe_sweep import SweepAttack
import hahoe_settings as cfg


class HahoeSweepTests(unittest.TestCase):
    def setUp(self):
        self.world=World([Rect(0,0,1600,100)])
        self.b=Hahoe(700);self.b.facing=1
        self.p=Player(820,100)

    def test_alternates_after_full_recovery_and_waits_for_combo(self):
        self.b.begin_draw(self.world)
        self.assertEqual(self.b.next_skill,'SWEEP')
        self.b.update(3,self.p,self.world)
        self.assertIsNone(self.b.attack)
        self.assertEqual(self.b.draw_cooldown,cfg.DRAW_INTERVAL)
        self.b.x=700;self.b.begin_cut(0);self.b.draw_cooldown=0
        self.b.update(.1,self.p,self.world)
        self.assertEqual(self.b.pattern,'COMBO')
        self.b.update(1,self.p,self.world);self.b.update(2,self.p,self.world)
        self.b.update(.1,self.p,self.world);self.assertIsNone(self.b.attack)
        self.b.update(1,self.p,self.world)
        self.assertIsInstance(self.b.attack,SweepAttack)
        self.assertEqual(self.b.next_skill,'DRAW')
        self.b.update(3,self.p,self.world)
        self.b.draw_cooldown=0;self.b.update(1,self.p,self.world)
        self.assertEqual(self.b.pattern,'DRAW')

    def test_front_and_back_take_one_hit_but_outside_is_safe(self):
        self.b.begin_sweep(self.world);a=self.b.attack
        front=Player(820,100);back=Player(610,100);outside=Player(920,100)
        combat=CombatSystem(self.world)
        for _ in range(140):
            a.update(.01,self.world);combat.begin_frame()
            for p in (front,back,outside):combat.update_target(p,.01)
            combat.resolve([a],[front,back,outside])
        self.assertEqual((front.hp,back.hp,outside.hp),(74,74,100))
        self.assertEqual(len(a.hit_targets),2)
        self.assertEqual(self.b.x,700)

    def test_wall_clips_both_warning_and_damage(self):
        for wall,p in ((Rect(800,100,820,500),Player(840,100)),
                       (Rect(640,100,660,500),Player(590,100))):
            world=World([Rect(0,0,1600,100),wall])
            self.b.begin_sweep(world);a=self.b.attack
            self.assertEqual(attack_telegraph(self.b).bounds,a.warning)
            if wall.left>self.b.x:self.assertEqual(a.bounds.right,wall.left)
            else:self.assertEqual(a.bounds.left,wall.right)
            a.elapsed=a.data.startup
            combat=CombatSystem(world);combat.resolve([a],[p])
            a.update(.01,world)
            self.assertEqual(p.hp,100);self.assertFalse(a.hit_effects)

    def test_warning_does_not_follow_player_and_no_invulnerability(self):
        self.b.begin_sweep(self.world);warning=self.b.attack.warning
        self.p.x=500
        self.b.update(.5,self.p,self.world)
        self.assertEqual(self.b.attack.warning,warning)
        self.assertFalse(self.b.invulnerable)

    def test_real_jump_and_move_out_clear_attack(self):
        for jump in (True,False):
            self.b.begin_sweep(self.world);a=self.b.attack
            self.p=Player(820,100);self.p.grounded=True
            combat=CombatSystem(self.world)
            for tick in range(360):
                dt=1/240
                self.p.update(dt,0 if jump else 1,jump and tick==180,self.world)
                a.update(dt,self.world);combat.begin_frame();combat.update_target(self.p,dt)
                combat.resolve([a],[self.p])
            self.assertEqual(self.p.hp,100)

    def test_all_frames_and_cancel(self):
        self.b.begin_sweep(self.world);a=self.b.attack
        seen=set()
        for tick in range(2140):
            a.elapsed=tick/1000;seen.add(pose(self.b))
        self.assertEqual(seen,{('sweep',i) for i in range(16)})
        self.b.stagger_remaining=2;self.b.on_combat_hit()
        self.assertIsNone(self.b.attack)
        self.assertEqual(self.b.next_skill,'DRAW')
        self.assertEqual(self.b.draw_cooldown,cfg.DRAW_INTERVAL)

    def test_hit_effect_is_once_per_target(self):
        self.b.begin_sweep(self.world);a=self.b.attack
        a.elapsed=a.data.startup
        combat=CombatSystem(self.world);combat.resolve([a],[self.p])
        a.update(.01,self.world);self.assertEqual(len(a.hit_effects),1)
        a.update(.01,self.world);self.assertEqual(len(a.hit_effects),1)
        a.update(.3,self.world);self.assertFalse(a.hit_effects)
