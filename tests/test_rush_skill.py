import unittest
import sdl2
from player import Player
from world import World, Rect
from combat_system import CombatSystem
from attack import Attack, AttackData
from training_dummy import TrainingDummy
from main import MapGame
import combat_skill_settings as cfg
from settings import MOVE_SPEED


class RushTests(unittest.TestCase):
    def setUp(self):
        self.p=Player(100,100)
        self.p.grounded=True
        self.world=World([Rect(-1000,0,3000,100)])

    def tick(self, duration, direction=0, held=False):
        left=duration
        while left>1e-9:
            dt=min(left,1/240)
            self.p.update(dt,direction,False,self.world,skill_s_held=held)
            left-=dt

    def release(self, charge):
        self.assertTrue(self.p.skills.start_s(self.p))
        self.tick(charge,held=True)
        self.assertTrue(self.p.skills.release_s(self.p))

    def test_tap_and_charge_damage_range_same_distance(self):
        for charge,damage,reach in ((.03,8,100),(.6,30,165)):
            self.setUp()
            self.release(charge)
            self.assertEqual(self.p.attack.phase,'ACTIVE')
            self.assertEqual(self.p.attack.data.damage,damage)
            self.assertEqual(self.p.attack.data.reach,reach)
            self.tick(cfg.S_DURATION)
            self.assertAlmostEqual(self.p.x,250)
            self.assertEqual(self.p.skills.s_charges,1)

    def test_distance_stable_across_frame_rates_and_both_directions(self):
        for fps in (30,60,144):
            for facing in (-1,1):
                self.setUp()
                self.p.facing=facing
                self.release(.01)
                for _ in range(fps):
                    self.p.update(1/fps,0,False,self.world)
                self.assertAlmostEqual(self.p.x,100+facing*cfg.S_DISTANCE)

    def test_charge_allows_jump_double_jump_turn_and_slower_movement(self):
        self.p.skills.start_s(self.p)
        self.tick(.1,direction=1,held=True)
        self.assertAlmostEqual(self.p.x,100+MOVE_SPEED*cfg.S_CHARGE_MOVE*.1)
        self.p.update(.01,-1,True,self.world,skill_s_held=True)
        self.assertEqual(self.p.jumps_used,1)
        self.assertEqual(self.p.facing,-1)
        self.p.update(.01,0,True,self.world,skill_s_held=True)
        self.assertEqual(self.p.jumps_used,2)
        self.assertEqual(self.p.skills.kind,'charge')

    def test_gravity_during_charge_suspended_only_during_rush(self):
        self.p.y=500
        self.p.grounded=False
        self.p.vy=-100
        self.p.skills.start_s(self.p)
        self.tick(.1,held=True)
        self.assertLess(self.p.y,490)
        y,vy=self.p.y,self.p.vy
        self.p.skills.release_s(self.p)
        self.tick(cfg.S_DURATION)
        self.assertAlmostEqual(self.p.y,y)
        self.assertAlmostEqual(self.p.vy,vy)
        self.tick(.05)
        self.assertLess(self.p.y,y)
        self.assertLess(self.p.vy,vy)

    def test_wall_stops_body_and_blocks_damage(self):
        self.world.solids.append(Rect(200,100,210,500))
        target=TrainingDummy()
        target.x,target.y=220,100
        self.release(.6)
        c=CombatSystem(self.world)
        for _ in range(40):
            self.tick(1/240)
            c.begin_frame()
            if self.p.attack:c.resolve([self.p.attack],[target])
        self.assertEqual(self.p.x,200-self.p.width)
        self.assertEqual(target.hp,200)

    def test_pierces_multiple_enemies_once(self):
        targets=[TrainingDummy(),TrainingDummy()]
        for t,x in zip(targets,(170,280)):
            t.x,t.y=x,100
        self.release(.6)
        c=CombatSystem(self.world)
        for _ in range(60):
            self.tick(1/240)
            c.begin_frame()
            if self.p.attack:c.resolve([self.p.attack],targets)
        self.assertEqual([t.hp for t in targets],[170,170])
        self.assertAlmostEqual(self.p.x,250)

    def test_hit_does_not_cancel_charge_but_death_does(self):
        self.p.skills.start_s(self.p)
        self.tick(.3,held=True)
        enemy=TrainingDummy()
        enemy.x,enemy.y,enemy.facing=50,100,1
        attack=Attack(enemy,AttackData('test',0,1,0,10,0,120,90))
        c=CombatSystem(self.world)
        c.resolve([attack],[self.p])
        self.assertEqual(self.p.hp,90)
        self.assertEqual(self.p.skills.kind,'charge')
        self.assertAlmostEqual(self.p.skills.charge,.3)
        self.p.hp=0
        self.p.on_combat_hit()
        self.assertFalse(self.p.skills.busy)
        self.assertIsNone(self.p.attack)

    def test_sequential_recharge_and_no_refund_on_cancel(self):
        for _ in range(2):
            self.p.skills.start_s(self.p)
            self.p.skills.cancel(self.p)
        self.assertEqual(self.p.skills.s_charges,0)
        self.assertFalse(self.p.skills.start_s(self.p))
        self.tick(8)
        self.assertEqual(self.p.skills.s_charges,1)
        self.assertAlmostEqual(self.p.skills.s_recharge,8)
        self.tick(8)
        self.assertEqual(self.p.skills.s_charges,2)

    def test_one_way_landing_and_ceiling_charge_jump(self):
        self.world.solids += [Rect(50,250,400,260,True),Rect(50,400,400,420)]
        self.p.y=270
        self.p.vy=-100
        self.p.grounded=False
        self.p.skills.start_s(self.p)
        self.tick(.1,held=True)
        self.assertEqual(self.p.y,260)
        self.p.update(.01,0,True,self.world,skill_s_held=True)
        self.tick(.2,held=True)
        self.assertLessEqual(self.p.y+self.p.height,400)
        self.assertEqual(self.p.skills.kind,'charge')

    def test_menu_freezes_charge_and_lost_input_never_auto_fires(self):
        g=MapGame()
        g.player.skills.start_s(g.player)
        g.player.skills.charge=.2
        g.inputs.held={sdl2.SDLK_s}
        g.inputs.pressed={sdl2.SDLK_ESCAPE}
        g.update(.1)
        self.assertEqual(g.player.skills.charge,.2)
        self.assertEqual(g.player.skills.s_recharge,8)
        g.update(.1)  # ESC back consumes this frame.
        g.inputs.pressed.clear()
        g.update(.01)
        self.assertIsNone(g.player.skills.kind)
        self.assertEqual(g.player.skills.s_charges,1)

    def test_charge_and_cooldown_persist_between_rooms_reset_on_new_run(self):
        g=MapGame()
        g.player.skills.start_s(g.player)
        g.enter_room(4)
        self.assertEqual(g.player.skills.s_charges,1)
        self.assertFalse(g.player.skills.busy)
        g.restart()
        self.assertEqual(g.player.skills.s_charges,2)

    def test_same_frame_tap_and_focus_loss(self):
        g=MapGame()
        g.inputs.pressed={sdl2.SDLK_s}
        g.inputs.released={sdl2.SDLK_s}
        g.update(.01)
        self.assertEqual(g.player.skills.kind,'rush')
        self.assertEqual(g.player.attack.data.damage,8)
        g.restart()
        g.player.skills.start_s(g.player)
        g.inputs.focus_lost=True
        g.inputs.released={sdl2.SDLK_s}
        g.update(.01)
        self.assertFalse(g.player.skills.busy)
        self.assertIsNone(g.player.attack)

    def test_giant_buff_scales_attack_but_preserves_terrain_body(self):
        self.p.abilities.giant_remaining=6
        self.p.refresh_stats()
        width,height=self.p.width,self.p.height
        self.release(.6)
        bounds=self.p.attack.bounds
        self.assertAlmostEqual(bounds.right-bounds.left,165*1.6)
        self.tick(cfg.S_DURATION)
        self.assertAlmostEqual(self.p.x,100+cfg.S_DISTANCE*.75)
        self.assertEqual((self.p.width,self.p.height),(width,height))

    def test_charge_blocks_other_actions_without_spending_them(self):
        self.p.skills.start_s(self.p)
        self.p.abilities.owned.add('blink')
        self.p.abilities.equip('blink')
        self.assertFalse(self.p.skills.start_a(self.p))
        self.assertFalse(self.p.abilities.use(self.p,self.world))
        self.assertFalse(self.p.start_dash())
        self.assertFalse(self.p.request_switch())
        self.assertEqual(self.p.dash_charges,2)
        self.assertEqual(self.p.skills.a_cooldown,0)
        self.assertEqual(self.p.skills.kind,'charge')


if __name__=='__main__':unittest.main()
