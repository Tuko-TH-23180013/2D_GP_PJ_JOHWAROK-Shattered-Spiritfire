import unittest
from map_route import ROOMS
from guard_aftermath import placements,ATLAS


class GuardAftermathTests(unittest.TestCase):
    def test_gradual_story_density_and_empty_approach(self):
        self.assertEqual([len(placements(r)) for r in ROOMS[:4]],[1,2,3,4])
        self.assertEqual(len(placements(ROOMS[5])),7)
        self.assertFalse(ROOMS[5].spawns or ROOMS[5].create_boss())

    def test_support_and_portal_access(self):
        for room in ROOMS:
            world=room.create_world();before=list(world.solids)
            for prop in placements(room):
                self.assertTrue(any(abs(s.top-prop.y)<.01 and s.left<=prop.x-prop.width/2
                    and s.right>=prop.x+prop.width/2 for s in world.solids))
                gate=room.boss_entrance
                if abs(gate.bottom-prop.y)<80:
                    self.assertTrue(prop.x+prop.width/2<gate.left or prop.x-prop.width/2>gate.right)
            self.assertEqual(before,world.solids)
            self.assertIs(placements(room),placements(room))

    def test_all_eight_source_rects_are_valid(self):
        w,h=ATLAS['size'];self.assertEqual(len(ATLAS['frames']),8)
        for x,y,cw,ch in ATLAS['frames']:
            self.assertGreater(cw,0);self.assertGreater(ch,0)
            self.assertLessEqual(x+cw,w);self.assertLessEqual(y+ch,h)
