import unittest
from attack import Attack
from combat_system import CombatSystem
from monsters import Monster, SPECS, Spiritfire, NORMAL_HITSTUN
from player import Player
from world import World, Rect


class MonsterTests(unittest.TestCase):
    def test_all_normal_hits_never_accumulate_stagger(self):
        from weapon_data import WEAPONS
        from demo_bosses import Hahoe, Guardian
        for kind in SPECS:
            enemy = Monster(kind,500)
            enemy.hp = 10000
            self.player.x = 460
            self.player.facing = 1
            combat = CombatSystem()
            for _ in range(12):
                a = Attack(self.player,WEAPONS['giant'].combo[1])
                a.elapsed = a.data.startup
                combat.begin_frame()
                combat.resolve([a],[enemy])
                self.assertEqual(enemy.hitstun_remaining,NORMAL_HITSTUN)
                self.assertEqual((enemy.stagger,enemy.stagger_remaining),(0,0))
                self.assertIsNone(enemy.stagger_limit)
                self.assertIsNone(enemy.attack)
        self.assertGreater(Hahoe(500).stagger_limit,0)
        self.assertGreater(Guardian(500).stagger_limit,0)

    def test_each_normal_hit_cancels_and_refreshes_hitstun(self):
        from monster_sprites import pose
        for kind in SPECS:
            enemy = Monster(kind, 500)
            enemy.attack = Attack(enemy, enemy.spec.attack)
            enemy.on_combat_hit()
            self.assertIsNone(enemy.attack)
            self.assertEqual(enemy.state, 'HURT')
            self.assertEqual(pose(enemy)[1], 4)
            self.advance(enemy, .5)
            self.assertIsNone(enemy.attack)
            enemy.on_combat_hit()
            self.assertEqual(enemy.hitstun_remaining, NORMAL_HITSTUN)
            self.advance(enemy, .5)
            self.assertEqual(enemy.state, 'HURT')
            self.advance(enemy, .4)
            self.assertIsNotNone(enemy.attack)

    def test_real_combo_hits_keep_normal_attack_cancelled(self):
        from weapon_data import WEAPONS
        for weapon in ('basic', 'giant'):
            enemy = Monster('jangseung', 500)
            enemy.hp = 1000
            self.player.x = 460
            self.player.facing = 1
            combat = CombatSystem()
            for data in WEAPONS[weapon].combo:
                attack = Attack(self.player, data)
                attack.elapsed = data.startup
                combat.begin_frame()
                combat.resolve([attack], [enemy])
                self.assertEqual(enemy.hitstun_remaining, NORMAL_HITSTUN)
                # 다음 준비 동작까지 맞고 있는 동안 반격이 나오지 않는다.
                self.advance(enemy, .74 if weapon == 'giant' else .40)
                self.assertIsNone(enemy.attack)

    def setUp(self):
        self.world = World([Rect(0, 0, 1600, 100), Rect(1600, 0, 1640, 720)])
        self.player = Player(580, 100)

    def advance(self, monster, seconds):
        for _ in range(round(seconds * 240)):
            monster.update(1 / 240, self.player, self.world)

    def test_all_patterns_finish_and_lock_direction(self):
        for kind in SPECS:
            with self.subTest(kind=kind):
                enemy = Monster(kind, 500, 180 if kind == 'sotdae' else 100)
                enemy.update(.001, self.player, self.world)
                self.assertIsNotNone(enemy.attack)
                attack = enemy.attack
                self.player.x = 0
                self.advance(enemy, .1)
                self.assertEqual(attack.facing, 1)
                self.assertEqual(enemy.facing, 1)
                self.advance(enemy, 1.8)
                self.assertIsNot(enemy.attack, attack)
                self.player.x = 580

    def test_bird_dives_through_drop_platform_and_stops_at_floor(self):
        for fps in (20,60,144):
            bird = Monster('sotdae', 500, 248)
            world = World([Rect(0,0,1200,100), Rect(400,182,700,190,True)])
            self.player.x = 500
            for _ in range(fps):
                bird.update(1/fps,self.player,world)
            self.assertAlmostEqual(bird.y,100)
            self.assertEqual(bird.state,'RECOVERY')

    def test_ember_emits_one_independent_projectile(self):
        enemy = Monster('ember', 500, 100)
        self.advance(enemy, .8)
        self.assertEqual(len(enemy.projectiles), 1)
        shot = enemy.projectiles[0]
        x = shot.x
        enemy.x -= 30
        shot.update(.1, self.world)
        self.assertAlmostEqual(shot.x, x + 31)
        enemy.hp = 0
        enemy.on_combat_hit()
        shot.update(.01, self.world)
        self.assertEqual(shot.phase, 'DONE')
        self.assertEqual(enemy.projectiles, [])

    def test_ember_does_not_chase_or_fire_without_detection(self):
        for x, y in ((1300, 100), (580, 400)):
            with self.subTest(x=x, y=y):
                enemy = Monster('ember', 500, 100)
                self.player.x, self.player.y = x, y
                self.advance(enemy, 5)
                self.assertEqual(enemy.state, 'PATROL')
                self.assertLessEqual(abs(enemy.x-500),88)
                self.assertIsNone(enemy.attack)
                self.assertEqual(enemy.projectiles, [])

    def test_ember_losing_detection_before_shot_cancels_at_all_frame_rates(self):
        for fps in (20, 60, 144):
            for x, y in ((1300, 100), (580, 400)):
                enemy = Monster('ember', 500, 100)
                self.player.x, self.player.y = 580, 100
                enemy.update(1 / fps, self.player, self.world)
                self.assertIsNotNone(enemy.attack)
                enemy.attack.elapsed = enemy.spec.attack.startup - .001
                self.player.x, self.player.y = x, y
                for _ in range(fps * 3):
                    enemy.update(1 / fps, self.player, self.world)
                self.assertIsNone(enemy.attack)
                self.assertEqual(enemy.projectiles, [])
                self.assertEqual(enemy.state, 'PATROL')

    def test_ember_reacquires_with_new_windup(self):
        enemy = Monster('ember', 500, 100)
        enemy.update(.01, self.player, self.world)
        old_attack = enemy.attack
        self.player.y = 400
        self.advance(enemy, 1)
        self.player.y = 100
        enemy.update(.01, self.player, self.world)
        self.assertIsNot(enemy.attack, old_attack)
        self.assertEqual(enemy.attack.phase, 'STARTUP')
        self.advance(enemy, .4)
        self.assertEqual(enemy.projectiles, [])
        self.advance(enemy, .3)
        self.assertEqual(len(enemy.projectiles), 1)

    def test_ember_detection_loss_keeps_already_emitted_shot(self):
        enemy = Monster('ember', 500, 100)
        self.advance(enemy, .8)
        shot = enemy.projectiles.pop()
        self.player.x = 1300
        self.advance(enemy, 3)
        self.assertEqual(enemy.projectiles, [])
        previous = shot.x
        shot.update(.01, self.world)
        self.assertGreater(shot.x, previous)

    def test_projectile_hits_once_and_stops_at_wall(self):
        enemy = Monster('ember', 500)
        enemy.facing = 1
        shot = Spiritfire(enemy)
        shot.x = self.player.x
        combat = CombatSystem()
        combat.resolve([shot], [self.player])
        self.assertEqual(self.player.hp, 88)
        shot.update(.01, self.world)
        self.assertEqual(shot.phase, 'DONE')
        shot = Spiritfire(enemy)
        shot.x = 1570
        shot.update(.1, self.world)
        self.assertEqual(shot.phase, 'DONE')
        self.assertLessEqual(shot.x + shot.width, 1600)

    def test_charge_stops_at_wall(self):
        for world in (self.world,):
            enemy = Monster('jige', 1550)
            enemy.facing = 1
            enemy.attack = Attack(enemy, enemy.spec.attack)
            enemy.attack.elapsed = enemy.spec.attack.startup
            enemy.update(.1, self.player, world)
            self.assertEqual(enemy.attack.phase, 'RECOVERY')
            self.assertLessEqual(enemy.x + enemy.width, 600 if world is not self.world else 1600)

    def test_ground_attack_leaves_platform_and_lands_at_multiple_rates(self):
        for kind in ('jige','onggi'):
            for fps in (20,60,144):
                world=World([Rect(0,0,1600,100),Rect(300,282,600,300,True)])
                enemy=Monster(kind,595,300)
                enemy.facing=1
                enemy.attack=Attack(enemy,enemy.spec.attack)
                enemy.attack.elapsed=enemy.spec.attack.startup
                for _ in range(fps): enemy.update(1/fps,self.player,world)
                self.assertGreater(enemy.x,600)
                self.assertAlmostEqual(enemy.y,100)

    def test_death_freezes_position_until_animation_finishes(self):
        for kind in SPECS:
            enemy = Monster(kind, 500, 170)
            enemy.hp = 0
            enemy.on_combat_hit()
            self.advance(enemy, .1)
            self.assertEqual((enemy.x, enemy.y), (500, 170))
            self.assertIsNone(enemy.attack)
            self.assertFalse(enemy.death_done)
            self.advance(enemy, 2)
            self.assertTrue(enemy.death_done)

    def test_dive_target_is_captured_during_startup(self):
        enemy = Monster('sotdae', 500, 250)
        enemy.update(.001, self.player, self.world)
        velocity = enemy.dive_velocity
        self.player.x = 300
        self.advance(enemy, .7)
        self.assertEqual(enemy.dive_velocity, velocity)
        self.assertGreater(enemy.x, 500)

    def test_mask_landing_ends_attack_window(self):
        enemy = Monster('mask', 500, 101)
        enemy.attack = Attack(enemy, enemy.spec.attack)
        enemy.attack.elapsed = enemy.spec.attack.startup + .2
        enemy.triggered = True
        enemy.vy = -300
        enemy.update(.02, self.player, self.world)
        self.assertEqual(enemy.y, 100)
        self.assertEqual(enemy.attack.phase, 'RECOVERY')

    def test_rice_burst_one_hit_per_attack(self):
        enemy = Monster('rice_chest', 500)
        enemy.facing = 1
        attack = Attack(enemy, enemy.spec.attack)
        attack.elapsed = attack.data.startup
        combat = CombatSystem()
        for _ in range(10):
            combat.begin_frame()
            self.player.hurt_invulnerability = 0
            combat.resolve([attack], [self.player])
        self.assertEqual(self.player.hp, 86)
