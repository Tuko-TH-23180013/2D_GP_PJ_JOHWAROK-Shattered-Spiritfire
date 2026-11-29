import unittest
from demo_bosses import Hahoe
from player import Player
from world import World,Rect
from combat_system import CombatSystem
from attack_telegraph import attack_telegraph
from hahoe_visual import pose
from hahoe_draw import DrawAttack
import hahoe_settings as cfg


class HahoeDrawTests(unittest.TestCase):
    def setUp(self):
        self.world=World([Rect(0,0,1600,100),Rect(1600,0,1640,720)])
        self.b=Hahoe(400);self.b.facing=1
        self.p=Player(600,100)

    def test_due_skill_waits_for_whole_combo_and_rest(self):
        self.b.begin_cut(0);self.b.draw_cooldown=.01
        self.b.update(.02,self.p,self.world)
        self.assertEqual(self.b.pattern,'COMBO')
        self.b.update(1,self.p,self.world)
        self.assertEqual(self.b.combo_index,1)
        self.b.update(2,self.p,self.world)
        self.assertIsNone(self.b.attack)
        self.b.update(.1,self.p,self.world)
        self.assertIsNone(self.b.attack)
        self.b.update(1,self.p,self.world)
        self.assertIsInstance(self.b.attack,DrawAttack)

    def test_warning_locks_direction_and_contains_all_swept_damage(self):
        for direction in (-1,1):
            self.b.x=700;self.b.facing=direction;self.b.begin_draw(self.world)
            a=self.b.attack;warning=a.warning
            self.p.x=1100 if direction<0 else 100
            self.assertEqual(attack_telegraph(self.b).bounds,warning)
            for _ in range(130):
                self.b.update(.01,self.p,self.world)
                self.assertEqual(a.facing,direction)
                self.assertEqual(a.warning,warning)
                if a.phase=='ACTIVE':
                    self.assertGreaterEqual(a.bounds.left,warning.left-1e-8)
                    self.assertLessEqual(a.bounds.right,warning.right+1e-8)
            self.assertAlmostEqual(abs(self.b.x-700),cfg.DRAW_DISTANCE,delta=10)

    def test_wall_caps_warning_movement_and_damage(self):
        for direction,x in ((1,1400),(-1,100)):
            world=World([Rect(0,0,1600,100),Rect(1600,0,1640,720),Rect(-40,0,0,720)])
            self.b.x=x;self.b.facing=direction;self.b.begin_draw(world)
            a=self.b.attack
            self.assertGreaterEqual(a.warning.left,0)
            self.assertLessEqual(a.warning.right,1600)
            self.b.update(1.32,self.p,world)
            self.assertGreaterEqual(self.b.x,0)
            self.assertLessEqual(self.b.x+self.b.width,1600)

    def test_gap_stops_body_before_missing_floor(self):
        world=World([Rect(0,0,600,100),Rect(700,0,1200,100)])
        self.b.begin_draw(world)
        self.assertEqual(self.b.attack.end_x,600-self.b.width)

    def test_pass_through_hits_once_but_jump_and_back_are_safe(self):
        self.b.begin_draw(self.world);a=self.b.attack
        airborne=Player(600,230);behind=Player(300,100)
        combat=CombatSystem(self.world)
        for _ in range(150):
            combat.begin_frame()
            for target in (self.p,airborne,behind):combat.update_target(target,.01)
            a.update(.01,self.world);combat.resolve([a],[self.p,airborne,behind])
        self.assertEqual(self.p.hp,100-cfg.DRAW_HIT.damage)
        self.assertEqual(airborne.hp,100);self.assertEqual(behind.hp,100)
        self.assertEqual(a.hit_targets,{self.p})

    def test_movement_is_dt_independent(self):
        endpoints=[]
        for dt in (.01,.04,.2):
            self.b.x=400;self.b.facing=1;self.b.begin_draw(self.world)
            a=self.b.attack
            for _ in range(round(2/dt)):a.update(dt,self.world)
            endpoints.append(self.b.x)
        self.assertEqual(endpoints,[700]*3)

    def test_ground_jump_physics_can_clear_late_rush(self):
        self.b.x=1000;self.b.facing=-1;self.b.begin_draw(self.world)
        self.p.x=700;self.p.grounded=True
        combat=CombatSystem(self.world)
        for tick in range(360):
            dt=1/240
            self.p.update(dt,0,tick==210,self.world)
            a=self.b.attack
            a.update(dt,self.world)
            combat.begin_frame();combat.update_target(self.p,dt)
            combat.resolve([a],[self.p])
        self.assertEqual(self.p.hp,100)

    def test_wall_blocks_target_and_hit_effect(self):
        world=World([Rect(0,0,1600,100),Rect(520,100,540,500)])
        self.p.x=550;self.b.begin_draw(world);a=self.b.attack
        combat=CombatSystem(world)
        for _ in range(150):
            a.update(.01,world);combat.begin_frame();combat.resolve([a],[self.p])
        self.assertEqual(self.p.hp,100)
        self.assertFalse(a.hit_targets)
        self.assertFalse(a.hit_effects)

    def test_stagger_cancels_skill_and_defers_next_use(self):
        self.b.begin_draw(self.world)
        self.b.stagger_remaining=2;self.b.on_combat_hit()
        self.assertIsNone(self.b.attack)
        self.assertEqual(self.b.draw_cooldown,cfg.DRAW_INTERVAL)
        self.b.update(.5,self.p,self.world)
        self.assertEqual(self.b.draw_cooldown,cfg.DRAW_INTERVAL)

    def test_sixteen_frames_and_no_invulnerability(self):
        self.b.begin_draw(self.world);a=self.b.attack
        seen=set()
        for i in range(2160):
            a.elapsed=i/1000
            seen.add(pose(self.b))
        self.assertEqual(seen,{('draw',i) for i in range(16)})
        self.assertFalse(self.b.invulnerable)

    def test_only_actual_hits_emit_contact_effect(self):
        self.b.begin_draw(self.world);a=self.b.attack
        a.update(.1,self.world);self.assertFalse(a.hit_effects)
        a.hit_targets.add(self.p);a.update(.01,self.world)
        self.assertEqual(len(a.hit_effects),1)
        a.update(.01,self.world);self.assertEqual(len(a.hit_effects),1)
        a.update(.3,self.world);self.assertFalse(a.hit_effects)
