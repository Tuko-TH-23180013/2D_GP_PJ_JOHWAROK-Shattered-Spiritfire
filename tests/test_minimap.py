import unittest
from types import SimpleNamespace
from world import World,Rect
from Ui.HUD.minimap import terrain,project,LEFT,BOTTOM,WIDTH,HEIGHT
from map_route import ROOMS


class MinimapTests(unittest.TestCase):
    def test_walls_and_one_way_platforms_have_different_geometry(self):
        stage=SimpleNamespace(width=1000,height=1000)
        shapes=terrain(World([Rect(200,100,300,600),Rect(400,500,600,520,True)]),stage)
        self.assertEqual(shapes[0],('solid',(*project(200,100,stage),*project(300,600,stage))))
        self.assertEqual(shapes[1][0],'platform')
        self.assertEqual(shapes[1][1][3]-shapes[1][1][1],2)

    def test_real_rooms_include_all_internal_structures_and_altar(self):
        for stage in ROOMS:
            world=stage.create_world()
            shapes=terrain(world,stage)
            for solid in stage.structures:
                if 0<=solid.left<solid.right<=stage.width and 0<=solid.bottom<solid.top<=stage.height:
                    self.assertIn(('solid',(*project(solid.left,solid.bottom,stage),*project(solid.right,solid.top,stage))),shapes)
            self.assertEqual(len(shapes),sum(min(s.right,stage.width)>max(0,s.left) and min(s.top,stage.height)>max(0,s.bottom) for s in world.solids))
            for _,(l,b,r,t) in shapes:
                self.assertTrue(LEFT<=l<=r<=LEFT+WIDTH)
                self.assertTrue(BOTTOM<=b<=t<=BOTTOM+HEIGHT)
