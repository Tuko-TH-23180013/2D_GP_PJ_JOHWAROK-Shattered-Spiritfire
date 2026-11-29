import unittest
from map_route import ROOMS
from tools.platform_route import walk_route
from monsters import SPECS


class PlatformStagesTests(unittest.TestCase):
    def test_theatre_and_altar_have_distinct_routes_and_clear_altar_sky(self):
        self.assertNotEqual(ROOMS[3].platforms,ROOMS[0].platforms)
        self.assertNotEqual(ROOMS[10].platforms,ROOMS[2].platforms)
        self.assertEqual(ROOMS[10].exit_position,(1700,100))
        gate=ROOMS[10].boss_entrance
        self.assertFalse(any(s.left<gate.right and s.right>gate.left for s in ROOMS[10].platforms))

    def test_basin_returns_from_floor_to_both_firing_shelves(self):
        from dataclasses import replace
        routes=(((970,100),(510,190),(350,280),(300,460)),
                ((970,100),(1430,190),(1580,280),(1560,460)))
        for route in routes:
            for fps in (20,60,144):
                for scale in (1,1.6):
                    p=walk_route(replace(ROOMS[0],route=route),scale,fps)
                    self.assertAlmostEqual(p.y,460)

    def test_granary_recovery_from_floor_to_high_entrance(self):
        from dataclasses import replace
        route=((100,100),(250,190),(500,280),(250,370),(500,460),(250,550),(180,640))
        for fps in (20,60,144):
            for scale in (1,1.6):
                player=walk_route(replace(ROOMS[7],route=route),scale,fps)
                self.assertAlmostEqual(player.y,640)

    def test_real_physics_routes_at_multiple_rates_and_enlargement(self):
        for room in ROOMS:
            for fps in (20,60,144):
                for scale in (1,1.6):
                    p = walk_route(room,scale,fps)
                    gate = room.boss_entrance
                    self.assertGreater(p.x+p.width,gate.left)
                    self.assertLess(p.x,gate.right)
                    self.assertAlmostEqual(p.y,gate.bottom)

    def test_normal_population_and_supported_spawns(self):
        for room in ROOMS:
            if room.category != 'normal': continue
            self.assertGreaterEqual(sum(len(z.spawns) for z in room.encounters),8 if room.art_theme=='workshop' else 12)
            self.assertGreaterEqual(room.boss_entrance.bottom,100)
            for zone in room.encounters:
                for kind,x,y in zone.spawns:
                    self.assertLess(x+SPECS[kind].size[0],room.width)
                    if kind in ('ember','sotdae'): continue
                    self.assertTrue(any(s.left<=x and x+SPECS[kind].size[0]<=s.right and s.top==y
                                        for s in room.create_world().solids),(room.name,kind,x,y))
