import unittest
from map_route import ROOMS
from player import Player
from monsters import Monster, Spiritfire
from world import World, Rect
from tests.test_special_abilities import grant


class PotteryRoomsTests(unittest.TestCase):
    def test_open_doorways_pass_enlarged_body_and_dash(self):
        world=ROOMS[2].create_world()
        for x in (840,1140,2240):
            p=Player(x,100)
            grant(p)
            p.abilities.use(p,world)
            # Visual/hurt size is bigger, terrain collider intentionally unchanged.
            self.assertGreater(p.body_scale,1)
            self.assertTrue(world.clear_line((x,100+p.height*p.body_scale),(x+140,100+p.height*p.body_scale)))
            p.start_dash()
            for _ in range(20): p.update(.01,1,False,world)
            self.assertGreater(p.x,x+90)

    def test_blink_stops_at_door_header_and_ceiling(self):
        world=ROOMS[2].create_world()
        p=Player(800,320)
        x,y=world.sweep_position(p,220,0)
        self.assertAlmostEqual(x+p.width,880)
        p=Player(400,300)
        x,y=world.sweep_position(p,0,220)
        self.assertAlmostEqual(y+p.height,460)

    def test_sight_and_projectile_blocked_by_real_header(self):
        world=ROOMS[2].create_world()
        enemy=Monster('ember',810,310)
        player=Player(970,300)
        self.assertFalse(enemy.detects_player(player,world))
        for _ in range(180): enemy.update(1/60,player,world)
        self.assertIsNone(enemy.attack)
        self.assertFalse(enemy.projectiles)
        enemy.facing=1
        shot=Spiritfire(enemy)
        shot.update(.25,world)
        self.assertEqual(shot.phase,'DONE')
        self.assertLessEqual(shot.x+shot.width,880)
        enemy.y=120
        player.y=100
        self.assertTrue(enemy.detects_player(player,world))

    def test_sight_ignores_one_way_but_not_solid_ceiling(self):
        self.assertTrue(World([Rect(0,150,500,170,True)]).clear_line((50,100),(70,250)))
        self.assertFalse(World([Rect(0,150,500,170)]).clear_line((50,100),(70,250)))
