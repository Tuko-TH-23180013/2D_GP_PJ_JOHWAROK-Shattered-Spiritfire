import unittest
import sdl2
from main import MapGame
from map_route import ROOMS
from encounter_settings import SPAWN_MONSTER_CLEARANCE

class SpawnCalmTests(unittest.TestCase):
    def test_normal_spawn_clearance_and_idle_entry(self):
        for i,r in enumerate(ROOMS):
            if r.category!='normal': continue
            sx,sy=r.start_position
            for kind,x,y in r.spawns:
                self.assertGreaterEqual((x-sx)**2+(y-sy)**2,SPAWN_MONSTER_CLEARANCE**2,(i,kind,x,y))
            g=MapGame()
            g.enter_room(i)
            positions=[(e.x,e.y) for e in g.enemies]
            for _ in range(300): g.update(1/60)
            self.assertTrue(g.player.spawn_protected)
            self.assertEqual(g.player.hp,g.player.max_hp)
            self.assertFalse(g.projectiles)
            self.assertTrue(all(e.attack is None and e.state=='PATROL' for e in g.enemies))
            self.assertNotEqual(positions,[(e.x,e.y) for e in g.enemies])

    def test_leaving_or_attacking_releases_once_and_restart_resets(self):
        for attack in (False,True):
            g=MapGame()
            if attack: g.inputs.pressed={sdl2.SDLK_x}
            else: g.player.x+=181
            g.update(.01)
            self.assertFalse(g.player.spawn_protected)
            g.inputs.pressed.clear()
            g.player.x,g.player.y=g.stage.start_position
            g.update(.01)
            self.assertFalse(g.player.spawn_protected)
            g.restart()
            self.assertTrue(g.player.spawn_protected)
        g.enter_room(6)
        self.assertFalse(g.player.spawn_protected)
