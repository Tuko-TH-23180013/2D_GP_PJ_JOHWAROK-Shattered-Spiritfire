import unittest
from types import SimpleNamespace
from player import Player
from world import World, Rect
from giant_visual import hop, geometry, effect, ground_impact, frame, ATLAS, source_rect


class GiantVisualTests(unittest.TestCase):
    def setUp(self):
        self.p = Player(500,100,'giant')
        self.p.grounded = True
        self.p.start_attack(1)
        self.p.attack.elapsed = self.p.attack.data.startup/2
        self.animation = SimpleNamespace(frame=0)

    def test_hop_does_not_move_collision_or_attack(self):
        p = self.p
        before = (p.bounds,p.hurt_bounds,p.attack.bounds,p.vy,p.jumps_used)
        self.assertAlmostEqual(hop(p),8)
        geometry(p,self.animation)
        self.assertEqual(before,(p.bounds,p.hurt_bounds,p.attack.bounds,p.vy,p.jumps_used))
        p.grounded = False
        self.assertEqual(hop(p),0)

    def test_real_jump_and_fall_disable_visual_hop(self):
        p = self.p
        p.update(.01,0,True,World())
        self.assertGreater(p.y,100)
        self.assertEqual(hop(p),0)
        self.assertIsNone(ground_impact(p,World()))
        p.vy = -100
        self.assertEqual(hop(p),0)
        self.assertEqual(frame(p,self.animation),2)

    def test_air_attack_has_no_fake_hop_even_after_landing(self):
        p = self.p
        p.grounded = False
        p.start_attack()
        p.attack.elapsed = p.attack.data.startup+.02
        self.assertEqual(effect(p)[0],3)
        p.grounded = True
        self.assertEqual(hop(p),0)
        self.assertIsNone(ground_impact(p,World()))

    def test_ground_effect_requires_ground_under_impact(self):
        p = self.p
        p.attack.elapsed = p.attack.data.startup+.02
        self.assertIsNotNone(ground_impact(p,World()))
        edge = World([Rect(0,0,540,100,True)])
        self.assertIsNone(ground_impact(p,edge))
        self.assertEqual(effect(p)[2],p.attack.bounds)

    def test_mirrored_feet_and_enlarged_geometry(self):
        p = self.p
        center = p.x+p.width/2
        right = geometry(p,self.animation)
        p.attack.facing = -1
        left = geometry(p,self.animation)
        self.assertAlmostEqual(right[0]+left[0],center*2)
        p.body_scale = 1.6
        big = geometry(p,self.animation)
        self.assertAlmostEqual(big[2],left[2]*1.6)

    def test_atlas_cells_and_contents_are_valid(self):
        for name,sheet in ATLAS.items():
            self.assertEqual(len(sheet['frames']),9)
            for i in range(9):
                x,y,w,h = source_rect(name,i,True)
                self.assertGreaterEqual(min(x,y),0)
                self.assertGreater(min(w,h),0)
                self.assertLessEqual(x+w,sheet['size'][0])
                self.assertLessEqual(y+h,sheet['size'][1])
