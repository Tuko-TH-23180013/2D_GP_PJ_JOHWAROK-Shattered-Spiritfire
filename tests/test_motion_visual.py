import unittest
from player import Player
from sprite_animation import HeroAnimation
import motion_visual as m


class MotionTests(unittest.TestCase):
    def test_run_tracks_distance_and_stops_at_wall(self):
        p = Player()
        p.grounded = True
        a = HeroAnimation()
        a.update(p,.01,p.x-20)
        self.assertEqual(a.run_distance,20)
        a.update(p,.01,p.x)
        self.assertEqual(a.run_distance,0)
        self.assertLess(m.frame(p,a),2)
        p.dash_remaining = .1
        a.update(p,.01,p.x-20)
        self.assertEqual(a.run_distance,0)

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
            for i in range(9):
                a.run_distance = (i+.1)/9*m.STRIDE_DISTANCE[weapon]
                frames.append(m.frame(p,a))
            self.assertEqual(frames,list(range(9,18)))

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
            for i in (*range(9),*range(9,18)):
                x,y,w,h = m.source_rect(weapon,i)
                self.assertGreaterEqual(min(x,y),0)
                self.assertGreater(min(w,h),0)
                size = (m.RUN_ATLAS[weapon+'_run'] if i >= 9 else m.ATLAS[weapon+'_motion'])['size']
                self.assertLessEqual(x+w,size[0])
                self.assertLessEqual(y+h,size[1])
