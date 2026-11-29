import unittest
from main import MapGame
import shop
from growth_settings import CONVERT_GOLD


class ShopTests(unittest.TestCase):
    def setUp(self):
        self.game = MapGame()
        self.game.enter_room(4)
        self.market = self.game.shops[4]
        self.game.rewards.gold = 200

    def test_purchase_reroll_and_revisit(self):
        g, m = self.game, self.market
        stock = m.stock[:]
        m.trade(g,'items')
        m.trade(g,'items')
        self.assertEqual(g.gear.pending.item_id,stock[0])
        g.gear.replace(0,g.player)
        self.assertEqual(g.gear.equipment.slots[0],stock[0])
        self.assertEqual(g.rewards.gold,200-shop.ITEM_PRICE)
        m.trade(g,'reroll')
        self.assertFalse(m.sold or set(stock).intersection(m.stock))
        g.enter_room(4)
        self.assertIs(g.shops[4],m)
        self.assertEqual(m.reroll_price,shop.REROLL_BASE+shop.REROLL_STEP)
        g.rewards.gold = 0
        before = m.stock[:]
        m.trade(g,'reroll')
        self.assertEqual((m.stock,m.rolls),(before,1))
        g.restart()
        self.assertFalse(g.shops)

    def test_meal_only_once_and_full_hp_free(self):
        g,m = self.game,self.market
        m.trade(g,'meal')
        self.assertFalse(m.meal_sold)
        self.assertEqual(g.rewards.gold,200)
        g.player.hp -= 10
        m.trade(g,'meal')
        m.trade(g,'reroll')
        m.trade(g,'meal')
        self.assertEqual(g.player.hp,g.player.max_hp)
        self.assertEqual(g.rewards.gold,200-shop.MEALS[0][1]-shop.REROLL_BASE)

    def test_all_dishes_share_one_purchase(self):
        for i,(_,price,amount) in enumerate(shop.MEALS):
            g = MapGame()
            g.enter_room(4,hp=10)
            market = g.shops[4]
            g.rewards.gold = price-1
            market.trade(g,'meal',i)
            self.assertFalse(market.meal_sold)
            g.rewards.gold = 200
            market.trade(g,'meal',i)
            market.trade(g,'meal',(i+1)%len(shop.MEALS))
            self.assertEqual((g.player.hp,g.rewards.gold),(10+amount,200-price))

    def test_full_slots_deliver_once_only_purchased_drops_settle(self):
        g,m = self.game,self.market
        g.gear.equipment.slots[:] = ['fang'] * len(g.gear.equipment.slots)
        m.trade(g,'items')
        m.trade(g,'items')
        self.assertEqual(len(g.gear.drops),1)
        g.gear.bank_drops(g.rewards)
        g.gear.bank_drops(g.rewards)
        self.assertEqual(g.rewards.gold,200-shop.ITEM_PRICE+CONVERT_GOLD)

    def test_draw_limit_independent_of_refresh(self):
        g,m = self.game,self.market
        for _ in range(shop.DRAW_LIMIT):
            m.trade(g,'draw')
        m.trade(g,'reroll')
        balance = g.rewards.gold
        m.trade(g,'draw')
        self.assertEqual((m.draws,g.rewards.gold),(shop.DRAW_LIMIT,balance))
        self.assertFalse(m.sold)
