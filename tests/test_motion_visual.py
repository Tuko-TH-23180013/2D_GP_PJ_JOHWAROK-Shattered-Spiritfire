import unittest
from player import Player
from sprite_animation import HeroAnimation
import motion_visual as m


class MotionTests(unittest.TestCase):
    def test_state_priority_and_double_jump(self):
        for weapon in ('basic','giant'):
            p = Player(weapon=weapon)
            a = HeroAnimation()
            p.grounded = True
            self.assertEqual(m.frame(p,a),0)
            a.clock = .6
            self.assertEqual(m.frame(p,a),1)
            p.grounded = False
            p.vy = 100
            p.jumps_used = 1
            self.assertEqual(m.frame(p,a),6)
            p.jumps_used = 2
            self.assertEqual(m.frame(p,a),8)
            p.vy = -1
            self.assertEqual(m.frame(p,a),7)
            p.dash_remaining = .1
            self.assertEqual(m.frame(p,a),5)
            p.start_attack()
            self.assertFalse(m.enabled(p))

    def test_run_cycle_and_form_rates(self):
        for weapon in ('basic','giant'):
            p = Player(weapon=weapon)
            p.grounded = True
            a = HeroAnimation()
            a.frame = 2
            frames = []
            for i in range(4):
                a.walk_clock = (i+.1)/m.RUN_RATE[weapon]
                frames.append(m.frame(p,a))
            self.assertEqual(frames,[2,3,4,3])

    def test_geometry_does_not_change_physics_and_mirrors(self):
        for weapon in ('basic','giant'):
            p = Player(500,100,weapon)
            a = HeroAnimation()
            before = vars(p).copy()
            right = m.geometry(p,a)
            self.assertEqual(before,vars(p))
            p.facing = -1
            left = m.geometry(p,a)
            self.assertAlmostEqual(left[0]+right[0],2*(p.x+p.width/2))
            p.body_scale = 1.6
            self.assertAlmostEqual(m.geometry(p,a)[2],left[2]*1.6)

    def test_atlas_cells(self):
        for weapon in ('basic','giant'):
            for i in range(9):
                x,y,w,h = m.source_rect(weapon,i)
                self.assertGreaterEqual(min(x,y),0)
                self.assertGreater(min(w,h),0)
                size = m.ATLAS[weapon+'_motion']['size']
                self.assertLessEqual(x+w,size[0])
                self.assertLessEqual(y+h,size[1])
