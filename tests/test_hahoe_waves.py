import unittest
from demo_bosses import Hahoe
from player import Player
from world import World,Rect
from combat_system import CombatSystem
import hahoe_settings as cfg


class HahoeWaveTests(unittest.TestCase):
    def setUp(self):
        self.world=World([Rect(0,0,1600,100)])
        self.b=Hahoe(700);self.b.begin_sweep(self.world)
        self.a=self.b.attack

    def emit(self):
        self.a.update(self.a.data.startup+self.a.data.active,self.world)
        return self.b.projectiles

    def test_emits_once_after_melee_and_moves_both_ways(self):
        self.a.update(self.a.data.startup,self.world)
        self.assertFalse(self.b.projectiles)
        self.a.update(self.a.data.active,self.world)
        shots=self.b.projectiles
        self.assertEqual([s.facing for s in shots],[-1,1])
        for shot in shots:
            x=shot.x;shot.update(.1,self.world)
            self.assertAlmostEqual(shot.x-x,shot.facing*cfg.SWEEP_WAVE_SPEED*.1)
            self.assertGreaterEqual(shot.bounds.left,self.a.warning.left)
            self.assertLessEqual(shot.bounds.right,self.a.warning.right)
        self.a.update(.2,self.world);self.assertEqual(len(shots),2)

    def test_both_distant_targets_take_single_damage(self):
        targets=[Player(350,100),Player(1100,100)]
        shots=self.emit();combat=CombatSystem(self.world)
        for _ in range(100):
            combat.begin_frame()
            for p in targets:combat.update_target(p,.01)
            for shot in shots:shot.update(.01,self.world)
            combat.resolve(shots,targets)
        self.assertEqual([p.hp for p in targets],[74,74])
        self.assertEqual(self.a.hit_targets,set(targets))

    def test_melee_hit_does_not_cancel_visible_waves_or_double_damage(self):
        p=Player(820,100);combat=CombatSystem(self.world)
        self.a.elapsed=self.a.data.startup;combat.resolve([self.a],[p])
        shots=self.emit();self.assertEqual(len(shots),2)
        p.x=1100;p.hurt_invulnerability=0
        for _ in range(90):
            combat.begin_frame()
            for shot in shots:shot.update(.01,self.world)
            combat.resolve(shots,[p])
        self.assertEqual(p.hp,74)
        self.assertTrue(all(not s.hit_targets for s in shots))

    def test_wall_stops_projectile_before_target(self):
        self.world.solids.append(Rect(1000,100,1020,300))
        self.b.begin_sweep(self.world);self.a=self.b.attack
        shots=self.emit();p=Player(1100,100);combat=CombatSystem(self.world)
        for _ in range(100):
            combat.begin_frame()
            for s in shots:s.update(.01,self.world)
            combat.resolve(shots,[p])
        self.assertEqual(p.hp,100)
        self.assertLessEqual(shots[1].x+shots[1].width,1000)

    def test_near_wall_does_not_spawn_beyond_wall(self):
        self.world.solids.append(Rect(800,100,820,300))
        self.b.begin_sweep(self.world);self.a=self.b.attack
        self.assertEqual([s.facing for s in self.emit()],[-1])

    def test_down_death_and_lifetime_remove_waves(self):
        for state in ('DOWN','DEAD','NORMAL'):
            self.b.state=state;self.b.hp=0 if state=='DEAD' else 300
            self.b.projectiles.clear();self.b.begin_sweep(self.world);self.a=self.b.attack
            shots=self.emit();self.b.state=state
            for s in shots:s.update(2,self.world)
            self.assertTrue(all(s.phase=='DONE' for s in shots))

    def test_no_damage_outside_telegraphed_range(self):
        p=Player(1300,100);shots=self.emit();combat=CombatSystem(self.world)
        for _ in range(100):
            combat.begin_frame()
            for s in shots:s.update(.01,self.world)
            combat.resolve(shots,[p])
        self.assertEqual(p.hp,100)
