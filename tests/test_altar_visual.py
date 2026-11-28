import unittest
from unittest.mock import Mock
from map_route import ROOMS
from stage_portal import ATLAS,reward_positions,draw_reward_chest
from reward_chest import RewardChest
from camera import Camera


class AltarTests(unittest.TestCase):
    def test_station_has_support_under_offerings_and_gate(self):
        for room in ROOMS:
            if room.category!='normal':continue
            gate=room.boss_entrance
            for x in (gate.left-215,gate.left-180,gate.left-90,gate.left+45):
                self.assertTrue(any(s.left<=x<=s.right and s.top==gate.bottom
                    for s in room.create_world().solids),room.name)
            self.assertEqual(reward_positions(gate,True),
                ((gate.left-180,gate.bottom),(gate.left-90,gate.bottom)))

    def test_atlas_regions_and_closed_open_feet(self):
        for sheet in ATLAS.values():
            width,height=sheet['size']
            for x,y,w,h in sheet['frames']:
                self.assertGreater(w*h,0)
                self.assertGreaterEqual(min(x,y),0)
                self.assertLessEqual(x+w,width)
                self.assertLessEqual(y+h,height)
        self.assertEqual(ATLAS['portal_atlas']['frames'][0][2:],ATLAS['portal_atlas']['frames'][1][2:])

    def test_reward_chest_opening_does_not_move_base(self):
        camera=Camera(2000,zoom=1.5)
        for kind in ('item','ability'):
            image=Mock()
            chest=RewardChest(kind,('fang',),500,100)
            draw_reward_chest(image,chest,camera)
            closed=image.clip_draw.call_args.args
            chest.claimed=True
            draw_reward_chest(image,chest,camera)
            opened=image.clip_draw.call_args.args
            self.assertAlmostEqual(closed[5]-closed[7]/2,opened[5]-opened[7]/2)
            self.assertLess(abs(closed[6]-opened[6]),1)
            self.assertGreater(opened[7],closed[7])
