import unittest
from player import Player
from sprite_animation import HeroAnimation
from dash_visual import DashTrail


class DashVisualTests(unittest.TestCase):
    def test_actual_path_only_and_expiry(self):
        p = Player()
        a = HeroAnimation()
        t = DashTrail()
        p.dash_remaining = .2
        before = vars(p).copy()
        t.update(p,a,.03,p.x)
        self.assertFalse(t.ghosts)  # 벽에 막혀 제자리면 생성하지 않는다.
        self.assertEqual(before,vars(p))
        p.x += 20
        t.update(p,a,.03,p.x-20)
        self.assertEqual(len(t.ghosts),1)
        self.assertEqual(t.ghosts[0].center[0],p.x+p.width/2)
        p.dash_remaining = 0
        t.update(p,a,.2,p.x)
        self.assertFalse(t.ghosts)

    def test_snapshot_keeps_form_direction_and_scale(self):
        p = Player(weapon='giant')
        p.body_scale = 1.6
        p.dash_remaining = .1
        p.dash_direction = -1
        t = DashTrail()
        t.update(p,HeroAnimation(),.03,p.x+10)
        g = t.ghosts[0]
        p.weapon = 'basic'
        self.assertEqual((g.weapon,g.facing,g.scale),('giant',-1,1.6))
        p.hp = 0
        t.update(p,HeroAnimation(),.01,p.x)
        self.assertFalse(t.ghosts)

    def test_animation_reset_clears_trails(self):
        p = Player()
        a = HeroAnimation()
        p.dash_remaining = .1
        a.update(p,.03,p.x-10)
        self.assertTrue(a.dash_trail.ghosts)
        self.assertFalse(HeroAnimation().dash_trail.ghosts)
