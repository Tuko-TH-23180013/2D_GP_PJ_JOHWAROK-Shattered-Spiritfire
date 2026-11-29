import unittest
from map_route import ROOMS
from Ui.HUD.location import ROOM_NAMES


class ExpandedRouteTests(unittest.TestCase):
    def test_story_order_scale_and_hud_names(self):
        self.assertEqual(len(ROOMS),13)
        self.assertEqual(len(ROOM_NAMES),len(ROOMS))
        self.assertEqual([r.art_theme for r in ROOMS if r.category=='normal'],
            ['courtyard','workshop','pottery','market','granary','cloister','forest','shrine'])
        self.assertEqual([r.width for r in ROOMS[7:11]],[2800,3000,3200,3400])
        self.assertLess(ROOMS[1].width,ROOMS[2].width)
        self.assertEqual([i for i,r in enumerate(ROOMS) if r.category=='save'],[4])

    def test_new_room_spawns_clear_solid_architecture(self):
        from combat_system import overlaps
        from world import Rect
        for room in (ROOMS[1],ROOMS[8]):
            for actor in room.create_enemies():
                body=Rect(actor.x,actor.y,actor.x+actor.width,actor.y+actor.height)
                self.assertFalse(any(overlaps(body,s) for s in room.structures))
