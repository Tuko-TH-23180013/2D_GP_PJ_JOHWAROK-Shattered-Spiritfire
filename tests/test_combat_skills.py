import unittest
from player import Player
from world import World, Rect
from combat_system import CombatSystem
from training_dummy import TrainingDummy
from main import MapGame
import sdl2


class SkillTests(unittest.TestCase):
    def setUp(self):
        self.world = World([Rect(-1000,0,2000,100)])
        self.p = Player(100,100)
        self.p.grounded = True

    def tick(self, seconds, **kwargs):
        for _ in range(round(seconds*240)):
            self.p.update(1/240,0,False,self.world,**kwargs)

    def test_flurry_five_hits_once_each_and_no_repeat(self):
        target = TrainingDummy()
        target.x,target.y = 165,100
        c = CombatSystem(self.world)
        self.assertTrue(self.p.skills.start_a(self.p))
        attacks = set()
        for _ in range(240):
            self.tick(1/240)
            c.begin_frame()
            if self.p.attack:
                c.resolve([self.p.attack],[target])
                if self.p.attack.hit_targets:
                    attacks.add(self.p.attack)
        self.assertEqual(len(attacks),5)
        self.assertEqual(target.hp,170)
        self.assertFalse(self.p.skills.start_a(self.p))
        self.assertFalse(self.p.skills.busy)

    def test_air_falls_and_cannot_change_form_or_normal_attack(self):
        self.p.y = 300
        self.p.grounded = False
        self.p.skills.start_a(self.p)
        attack = self.p.attack
        self.p.request_attack()
        self.assertIs(self.p.attack,attack)
        self.assertFalse(self.p.request_switch())
        self.tick(.2)
        self.assertLess(self.p.y,300)
        self.assertEqual(self.p.weapon,'basic')

    def test_short_hitstun_preserves_existing_longer_stun(self):
        from monsters import Monster
        target = Monster('jangseung',165,100)
        self.p.skills.start_a(self.p)
        self.tick(.11)
        c = CombatSystem(self.world)
        c.resolve([self.p.attack],[target])
        self.assertAlmostEqual(target.hitstun_remaining,.055)
        target.hitstun_remaining = .5
        self.p.attack.hit_targets.clear()
        c.begin_frame()
        c.resolve([self.p.attack],[target])
        self.assertAlmostEqual(target.hitstun_remaining,.5)

    def test_pause_room_change_and_new_run(self):
        g = MapGame()
        g.player.skills.start_a(g.player)
        remaining = g.player.skills.a_cooldown
        g.inputs.pressed = {sdl2.SDLK_ESCAPE}
        g.update(.1)
        self.assertEqual(g.player.skills.a_cooldown,remaining)
        g.enter_room(4)
        self.assertFalse(g.player.skills.busy)
        self.assertEqual(g.player.skills.a_cooldown,remaining)
        g.restart()
        self.assertEqual(g.player.skills.a_cooldown,0)

    def test_giant_form_cannot_use_basic_skill(self):
        self.p.weapon = 'giant'
        self.assertTrue(self.p.skills.start_a(self.p))
        self.assertEqual(self.p.skills.kind,'giant_thrust')
        self.assertEqual(self.p.skills.a_cooldown,0)

    def test_dash_cancel_discards_remaining_hits_without_refund(self):
        self.p.skills.start_a(self.p)
        self.tick(.12)
        self.p.dash_charges = 0
        self.assertFalse(self.p.start_dash())
        self.assertTrue(self.p.skills.busy)
        self.p.dash_charges = 1
        self.assertTrue(self.p.start_dash())
        self.assertFalse(self.p.skills.busy)
        self.assertIsNone(self.p.attack)
        self.assertGreater(self.p.skills.a_cooldown,7)
        self.assertEqual(self.p.dash_charges,0)
        self.tick(.8)
        self.assertIsNone(self.p.attack)


if __name__ == '__main__':
    unittest.main()
