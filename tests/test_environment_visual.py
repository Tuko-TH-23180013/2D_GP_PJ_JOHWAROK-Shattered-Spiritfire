import unittest
from unittest.mock import Mock,patch
from map_route import ROOMS
from camera import Camera
from environment_visual import enabled,decorations,STYLES,EnvironmentVisual


class EnvironmentVisualTests(unittest.TestCase):
    def test_final_arena_continues_the_last_combat_room_theme(self):
        rooms=[r for r in ROOMS if enabled(r)]
        self.assertEqual(len(rooms),len(ROOMS))
        from environment_visual import GUARDIAN_PLATES
        self.assertEqual({r.art_theme for r in rooms},set(STYLES) | set(GUARDIAN_PLATES))
        for r in ROOMS:
            if r.category == 'main':
                previous_combat = [room for room in ROOMS if room.category == "normal"][-1]
                self.assertNotEqual(r.art_theme,previous_combat.art_theme)
                self.assertEqual([room.art_theme for room in ROOMS[-2:]],['guardian_walk','guardian_heart'])

    def test_props_rest_on_supports_and_keep_portal_space(self):
        for r in ROOMS:
            world=r.create_world()
            for index,x,y,height in decorations(r):
                self.assertTrue(any(s.left<=x<=s.right and s.top==y for s in world.solids))
                self.assertGreater(height,0)
                self.assertIn(index,range(18))
                if r.category=='normal':
                    self.assertFalse(abs(x-r.exit_position[0])<270 and abs(y-r.exit_position[1])<210)

    def test_terrain_render_is_read_only_and_partial_tiles_stay_bounded(self):
        visual=EnvironmentVisual.__new__(EnvironmentVisual)
        visual.tile=Mock()
        for r in ROOMS:
            if not enabled(r):continue
            world=r.create_world()
            before=list(world.solids)
            camera=Camera(r.width,zoom=1.5)
            camera.x=137
            with patch('pico2d.pico2d.draw_rectangle'):
                visual.draw_terrain(r,world,camera)
            self.assertEqual(world.solids,before)
        for call in visual.tile.call_args_list:
            self.assertGreater(call.args[3],0)
            self.assertLessEqual(call.args[3],96)
            self.assertGreater(call.args[4],0)
            self.assertLessEqual(call.args[4],96)
