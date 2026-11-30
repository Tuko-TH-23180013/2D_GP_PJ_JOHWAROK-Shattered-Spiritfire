import unittest

from attack import Attack, BASIC_COMBO
from combat_system import CombatSystem
from map_route import ROOMS
from player import Player


class SacredTreeBasicTests(unittest.TestCase):
    def setUp(self):
        self.boss = ROOMS[-1].create_boss()
        self.player = Player(160, 100)
        self.world = ROOMS[-1].create_world()

    def test_sweep_travels_inside_warning_on_each_side(self):
        for direction in (-1, 1):
            self.player.x = self.boss.x + self.boss.width/2 + direction*315
            self.boss.begin(self.player, 'STEP')
            a = self.boss.attack
            warning, = a.warning_zones
            start = a.sled_x
            trunk = self.boss.x
            self.boss.sync_limbs(self.world,self.player)
            ledges = tuple(self.boss.limbs)
            for _ in range(350):
                self.boss.update(1/240, self.player, self.world)
                self.boss.sync_limbs(self.world,self.player)
                self.assertEqual(tuple(self.boss.limbs),ledges)
                if a.phase == 'ACTIVE':
                    self.assertEqual(self.boss.x,trunk)
                    area, = a.zones
                    self.assertAlmostEqual((area.left+area.right)/2,a.sled_x)
                    self.assertLessEqual(warning.left-.01, area.left)
                    self.assertLessEqual(area.right, warning.right+.01)
            self.assertAlmostEqual((start-a.sled_x)*direction, 360)
            self.assertEqual(warning.right-warning.left, 474)

    def test_phase_one_area_pool_and_fused_attacks(self):
        from unittest.mock import patch
        from sacred_tree import MOVES
        self.boss.last_area='ROOTS'
        self.boss.cooldown=self.boss.area_timer=0
        with patch('sacred_tree.choice',return_value='SHADOW') as pick:
            self.boss.update(.01,self.player,self.world)
        self.assertCountEqual(pick.call_args.args[0],('QUAKE','SHADOW'))
        self.assertEqual(self.boss.pattern,'SHADOW')
        for move in MOVES:
            self.boss.phase_number=1
            self.boss.begin(self.player,move)
            normal=self.boss.attack
            self.boss.phase_number=2
            self.boss.begin(self.player,move)
            self.assertGreater(self.boss.attack.data.damage,normal.data.damage)
            if move=='SHADOW':
                self.assertLess(self.boss.attack.shelter_half,normal.shelter_half)

    def test_prediction_locks_before_player_reverses(self):
        self.boss.cooldown=10
        self.boss.update(.05,self.player,self.world)
        self.player.x+=15
        self.boss.update(.05,self.player,self.world)
        self.boss.begin(self.player,'GRASP')
        attack=self.boss.attack
        self.assertEqual(attack.target,self.player.x+self.player.width/2+64)
        warning=attack.warning_zones
        self.player.x-=120
        self.boss.update(.05,self.player,self.world)
        self.assertEqual(attack.zones,warning)

    def test_landed_wrist_can_take_one_counterhit(self):
        self.boss.begin(self.player, 'SWING')
        a = self.boss.attack
        a.elapsed = a.data.startup + a.data.active + .05
        self.player.x = a.wrist_x()-100
        self.player.facing = 1
        hit = Attack(self.player, BASIC_COMBO[0])
        hit.elapsed = hit.data.startup
        combat = CombatSystem(self.world)
        combat.resolve([hit], [self.boss])
        combat.begin_frame()
        combat.resolve([hit], [self.boss])
        self.assertEqual(self.boss.hp, self.boss.max_hp-hit.data.damage)

    def test_guard_grows_across_down_and_fusion(self):
        boss = self.boss
        boss.update(20, self.player, self.world)
        self.assertEqual(boss.stagger_limit, 765)
        boss.stagger_remaining = 2
        boss.on_combat_hit()
        boss.on_combat_hit()
        self.assertEqual((boss.down_count, boss.stagger_limit), (1, 1005))
        boss.stagger_remaining = 0
        boss.update(.01, self.player, self.world)
        boss.update(.71, self.player, self.world)
        self.assertFalse(boss.can_accumulate_stagger)
        boss.hp = 0
        boss.on_combat_hit()
        boss.update(3.5, self.player, self.world)
        self.assertEqual((boss.phase_number,boss.hp,boss.stagger_limit), (2,2300,1005))
        boss.update(8.01, self.player, self.world)
        self.assertTrue(boss.can_accumulate_stagger)
