import unittest
from demo_bosses import Hahoe
from player import Player
from world import World,Rect
from combat_system import CombatSystem
from attack_telegraph import attack_telegraph
from hahoe_visual import pose,ATLAS
import hahoe_settings as cfg


class HahoeComboTests(unittest.TestCase):
    def setUp(self):
        self.world=World([Rect(0,0,1600,100),Rect(1600,0,1640,720)])
        self.b=Hahoe(500);self.p=Player(580,100);self.b.cooldown=0
        self.b.update(.01,self.p,self.world)

    def test_second_cut_retargets_then_locks_facing(self):
        first=self.b.attack
        first.hit_targets.add(self.p)
        self.p.x=400
        self.b.update(sum((first.data.startup,first.data.active,first.data.recovery)),self.p,self.world)
        self.assertEqual(self.b.combo_index,1)
        self.assertIsNot(first,self.b.attack)
        self.assertNotIn(self.p,self.b.attack.hit_targets)
        self.assertEqual(first.facing,1)
        self.assertEqual(self.b.attack.facing,-1)
        self.p.x=650
        self.b.update(.1,self.p,self.world)
        self.assertEqual(self.b.attack.facing,-1)
        self.b.update(2,self.p,self.world)
        self.assertIsNone(self.b.attack)
        self.assertEqual(self.b.cooldown,cfg.COMBO_REST)

    def test_down_cancels_second_hit_and_wake_restarts_first(self):
        self.b.stagger_remaining=2;self.b.on_combat_hit()
        self.assertIsNone(self.b.combo_index)
        self.assertIsNone(self.b.attack)
        CombatSystem().update_target(self.b,2)
        self.b.update(.01,self.p,self.world);self.b.update(.7,self.p,self.world)
        self.b.update(.5,self.p,self.world)
        self.assertEqual(self.b.combo_index,0)

    def test_frames_are_phase_driven_and_warning_hidden(self):
        self.assertIsNone(attack_telegraph(self.b))
        for index in (0,1):
            self.b.begin_cut(index);a=self.b.attack
            seen=set()
            for tick in range(1000):
                a.elapsed=tick/1000*(a.data.startup+a.data.active+a.data.recovery)
                seen.add(pose(self.b)[1])
            self.assertEqual(seen,set(range(12)))
        self.assertEqual(sum(len(ATLAS[n]['frames']) for n in ('motion','slash','downslash','reactions','draw','sweep')),80)

    def test_each_cut_deals_weak_damage_once(self):
        combat=CombatSystem(self.world)
        for index in (0,1):
            self.b.begin_cut(index);a=self.b.attack;a.elapsed=a.data.startup
            self.p.hurt_invulnerability=0;before=self.p.hp
            combat.begin_frame();combat.resolve([a],[self.p])
            self.assertEqual(before-self.p.hp,cfg.COMBO[index].damage)
            self.p.hurt_invulnerability=0
            combat.begin_frame();combat.resolve([a],[self.p])
            self.assertEqual(before-self.p.hp,cfg.COMBO[index].damage)

    def test_second_step_stops_at_wall(self):
        self.b.x=1540;self.b.facing=1;self.b.begin_cut(1)
        self.b.attack.elapsed=self.b.attack.data.startup
        self.b.update(.16,self.p,self.world)
        self.assertLessEqual(self.b.x+self.b.width,1600)
