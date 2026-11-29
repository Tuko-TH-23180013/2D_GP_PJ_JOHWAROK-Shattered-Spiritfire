import unittest
import sdl2
from main import MapGame
from reward_chest import RewardChest
from world import World,Rect
import growth_settings as cfg


class ItemSettlementTests(unittest.TestCase):
    def test_open_only_unlocks_and_portal_banks_once(self):
        g=MapGame();g.enter_room(2)
        g.enemies.clear();g.encounters.completed=len(g.stage.encounters)
        g.encounters.cleared=set(range(len(g.stage.encounters)))
        g.gear.award(g);c=g.gear.chests[0]
        self.assertFalse(g.portal_open)
        c.opened=True
        self.assertTrue(g.portal_open)
        d=g.gear.add_drop('mirror',g.player)
        before=g.rewards.gold
        g.player.x=g.stage.boss_entrance.left+50
        g.player.y=g.stage.boss_entrance.bottom
        g.inputs.pressed={sdl2.SDLK_f}
        g.update(.01)
        self.assertEqual(g.room_index,3)
        self.assertEqual(g.rewards.gold,before+2*cfg.CONVERT_GOLD)
        self.assertTrue(d.consumed and c.claimed)
        g.gear.bank_drops(g.rewards)
        self.assertEqual(g.rewards.gold,before+2*cfg.CONVERT_GOLD)

    def test_consumed_and_unopened_and_ability_not_banked(self):
        g=MapGame()
        d=g.gear.add_drop('fang',g.player);d.consumed=True
        g.gear.chests=[RewardChest('item',('fang',),100),
                       RewardChest('ability',('blink',),100,opened=True)]
        g.gear.bank_drops(g.rewards)
        self.assertEqual(g.rewards.gold,0)
        d.consumed=False
        g.restart()
        self.assertEqual(g.rewards.gold,0)

    def test_nonduplicate_hold_converts_without_equipping(self):
        g=MapGame();d=g.gear.add_drop('mirror',g.player)
        g.inputs.pressed={sdl2.SDLK_f};g.inputs.held={sdl2.SDLK_f}
        for _ in range(61):
            g.gear.update_field(g,1/60);g.inputs.pressed.clear()
        self.assertTrue(d.consumed)
        self.assertNotIn('mirror',g.gear.equipment.slots)
        self.assertEqual(g.rewards.gold,cfg.CONVERT_GOLD)

    def test_forward_throw_lands_and_wall_blocks(self):
        for facing in (-1,1):
            g=MapGame();g.player.x=200;g.player.y=100;g.player.facing=facing
            d=g.gear.add_drop('bell',g.player);x=d.x
            w=World([Rect(0,0,600,100)])
            d.update(1,w)
            self.assertGreater((d.x-x)*facing,0)
            self.assertEqual((d.y,d.vx,d.vy),(100,0,0))
        g.player.facing=1;d=g.gear.add_drop('bell',g.player)
        w=World([Rect(0,0,600,100),Rect(240,100,260,300)])
        d.update(1,w)
        self.assertLessEqual(d.x+d.width,240)
