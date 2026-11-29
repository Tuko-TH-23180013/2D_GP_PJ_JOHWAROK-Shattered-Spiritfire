import unittest
from player import Player
from world import World,Rect
from monsters import Monster
from combat_system import CombatSystem
from main import MapGame


class GiantFeedbackTests(unittest.TestCase):
    def setup_hit(self):
        p=Player(100,100,'giant');p.skills.start_a(p);p.attack.elapsed=.23
        target=Monster('jangseung',165,100)
        c=CombatSystem(World([Rect(0,0,1000,100)]))
        return p,target,c

    def test_only_actual_hit_once_and_multitarget_not_stacked(self):
        p,t,c=self.setup_hit()
        c.resolve([p.attack],[t]);f=p.skills.feedback
        self.assertEqual(len(f.hits),1);self.assertEqual(f.stop,.045)
        c.begin_frame();c.resolve([p.attack],[t])
        self.assertEqual(len(f.hits),1)
        t2=Monster('jangseung',175,100)
        c.resolve([p.attack],[t2])
        self.assertEqual(len(f.hits),2);self.assertEqual(f.stop,.045)
        f.tick(.4);self.assertEqual(f.offset,(0.,0.));self.assertFalse(f.hits)

    def test_miss_and_wall_no_feedback(self):
        p,t,c=self.setup_hit();t.x=700
        c.resolve([p.attack],[t]);self.assertEqual(p.skills.feedback.stop,0)
        t.x=200;c.world.solids.append(Rect(150,100,160,300))
        c.resolve([p.attack],[t]);self.assertFalse(p.skills.feedback.hits)

    def test_hitstop_freezes_world_and_cooldown_then_resumes(self):
        g=MapGame();g.enter_room(4,weapon='giant')
        g.player.skills.start_a(g.player);g.player.attack.elapsed=.23
        t=Monster('jangseung',g.player.x+55,100)
        g.combat.resolve([g.player.attack],[t])
        before=(g.elapsed,g.player.x,g.player.skills.giant_a_cooldown)
        g.update(.016)
        self.assertEqual(before,(g.elapsed,g.player.x,g.player.skills.giant_a_cooldown))
        for _ in range(10):g.update(.016)
        self.assertGreater(g.elapsed,before[0])
        g.enter_room(4)
        self.assertFalse(g.player.skills.feedback.hits)
        self.assertEqual(g.camera.shake,(0.,0.))
