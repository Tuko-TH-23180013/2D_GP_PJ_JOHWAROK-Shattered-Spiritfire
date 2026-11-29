import unittest
from player import Player
from monsters import Monster, SPECS
from demo_bosses import Hahoe, Guardian
from combat_system import CombatSystem
from world import World, Rect
from normal_monster_visual import frame
import combat_skill_settings as cfg


class SkillStunTests(unittest.TestCase):
    def setUp(self):
        self.p=Player(100,100)
        self.p.grounded=True
        self.world=World([Rect(-1000,0,2000,100)])
        self.combat=CombatSystem(self.world)

    def rush(self,charge=cfg.S_CHARGE_TIME):
        self.p.skills.start_s(self.p)
        self.p.skills.charge=charge
        self.p.skills.release_s(self.p)
        return self.p.attack

    def test_all_normal_species_stunned_without_stagger_or_down_pose(self):
        for kind in SPECS:
            target=Monster(kind,160,100)
            target.hp=999
            self.p.skills.cancel(self.p)
            self.p.skills.s_charges=2
            attack=self.rush()
            self.combat.begin_frame()
            self.combat.resolve([attack],[target])
            self.assertAlmostEqual(target.skill_stun_remaining,.45)
            self.assertEqual(target.stagger,0)
            self.assertEqual(target.stagger_remaining,0)
            self.assertEqual(target.state,'STUN')
            self.assertEqual(frame(target),0)
            x=target.x
            target.update(.2,self.p,self.world)
            self.assertEqual(target.x,x)
            self.assertIsNone(target.attack)
            target.update(.3,self.p,self.world)
            self.assertEqual(target.skill_stun_remaining,0)

    def test_tap_and_partial_charge_do_not_stun(self):
        for charge in (.01,.3,cfg.S_CHARGE_TIME-.01):
            self.setUp()
            target=Monster('jangseung',160)
            self.combat.resolve([self.rush(charge)],[target])
            self.assertEqual(target.skill_stun_remaining,0)

    def test_bosses_keep_stagger_behavior_without_extra_stun(self):
        for target in (Hahoe(),Guardian()):
            target.x,target.y=160,100
            self.setUp()
            self.combat.resolve([self.rush()],[target])
            self.assertEqual(getattr(target,'skill_stun_remaining',0),0)
            self.assertEqual(target.stagger,4)
            self.assertNotEqual(target.state,'DOWN')

    def test_stun_refresh_not_add_and_gravity_continues(self):
        target=Monster('jangseung',160,300)
        target.apply_skill_stun(.45)
        target.update(.2,self.p,self.world)
        self.assertLess(target.y,300)
        target.apply_skill_stun(.45)
        self.assertEqual(target.skill_stun_remaining,.45)
        target.hp=0
        target.on_combat_hit()
        self.assertEqual(target.skill_stun_remaining,0)

    def test_wall_and_duplicate_hit_do_not_apply_extra_stun(self):
        target=Monster('jangseung',180)
        attack=self.rush()
        self.world.solids.append(Rect(150,100,155,400))
        self.combat.resolve([attack],[target])
        self.assertEqual(target.skill_stun_remaining,0)
        self.world.solids.pop()
        self.combat.resolve([attack],[target])
        target.update(.1,self.p,self.world)
        before=target.skill_stun_remaining
        self.combat.begin_frame()
        self.combat.resolve([attack],[target])
        self.assertEqual(target.skill_stun_remaining,before)


if __name__=='__main__':unittest.main()
