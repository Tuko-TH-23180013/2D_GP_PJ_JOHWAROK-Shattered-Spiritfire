import unittest
from dataclasses import replace
from unittest.mock import patch
import sdl2
from main import MapGame
from map_route import ROOMS
from world import Rect


class PortalTests(unittest.TestCase):
    def test_visual_reveal_follows_rewards_and_pauses(self):
        g=MapGame()
        g.update(.1)
        self.assertEqual(g.portal_visual.progress,0)
        g.portal_visual.update(.2,True)
        before=g.portal_visual.progress
        g.gear.open=True
        g.update(1)
        self.assertEqual(g.portal_visual.progress,before)
        g.enter_room(2)
        self.assertEqual(g.portal_visual.progress,0)

    def test_tall_stage_keeps_player_below_hud(self):
        g = MapGame()
        g.player.y = 700
        g.camera.follow(g.player)
        self.assertAlmostEqual(g.camera.screen_point(g.player.x,g.player.y+g.player.height)[1],440)
    def test_raised_portal_requires_overlap_not_only_horizontal_position(self):
        rooms = list(ROOMS)
        rooms[0] = replace(rooms[0],encounters=(),spawns=(),height=1200,
                           exit_position=(1800,400),platforms=(Rect(1700,380,2000,400,True),))
        with patch('map_route.ROOMS',tuple(rooms)):
            g = MapGame()
            g.gear.award(g)
            for chest in g.gear.chests:
                g.gear.chest_open = chest
                chest.selected = 0
                chest.claim(g)
                if g.gear.open:
                    g.gear.toggle(g.player)
            for x,y in ((1810,100),(2000,400)):
                g.player.x,g.player.y = x,y
                g.inputs.pressed = {sdl2.SDLK_f}
                g.update(.01)
                self.assertEqual(g.room_index,0)
            g.player.x,g.player.y = 1810,400
            g.inputs.pressed = {sdl2.SDLK_f}
            g.update(.01)
            self.assertEqual(g.room_index,1)

    def test_no_collision_barrier_in_tall_room(self):
        room = replace(ROOMS[0], height=1200)
        world = room.create_world()
        from encounter_flow import EncounterFlow
        before = list(world.solids)
        EncounterFlow(room.encounters, room.create_enemies())
        self.assertEqual(world.solids, before)
