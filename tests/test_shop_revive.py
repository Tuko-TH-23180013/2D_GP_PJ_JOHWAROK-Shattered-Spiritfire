import unittest
import sdl2
from main import MapGame
from attack import Attack
from monsters import Monster, Spiritfire


def exit_shop(game):
    finish_life(game)
    gate = game.stage.boss_entrance
    game.player.x, game.player.y = gate.left+10, gate.bottom
    game.player.grounded = True
    game.inputs.pressed = {sdl2.SDLK_f}
    game.update(.02)
    for _ in range(52):
        if not game.crossing:
            break
        game.inputs.pressed.clear()
        game.update(1/60)


def finish_life(game):
    for _ in range(360):
        if game.life is None or game.life.state=='dead':
            return
        game.inputs.pressed.clear()
        game.update(1/60)
    raise AssertionError('life animation did not finish')


class ShopReviveTests(unittest.TestCase):
    def test_entry_grants_without_interaction_and_return_does_not_recharge(self):
        g = MapGame()
        self.assertFalse(g.revive_available)
        g.enter_room(4, hp=30)
        self.assertTrue(g.revive_available)
        self.assertEqual(g.saved_room, 4)
        exit_shop(g)
        self.assertEqual(g.room_index, 5)
        g.player.hp = 0
        g.update(.01)
        finish_life(g)
        self.assertEqual(g.room_index, 4)
        self.assertFalse(g.revive_available)
        self.assertEqual(g.retry_room, 5)
        self.assertEqual(g.player.hp, g.player.max_hp)
        g.enter_room(4)
        g.inputs.pressed = {sdl2.SDLK_f}
        g.player.x = 640
        g.update(.02)
        self.assertTrue(g.revive_available)
        g.enter_room(11)
        self.assertEqual(g.saved_room,11)
        g.enter_room(13)
        g.player.hp=0
        g.update(.01)
        finish_life(g)
        self.assertEqual(g.room_index,11)
        self.assertFalse(g.revive_available)
        exit_shop(g)
        self.assertEqual(g.room_index,13)

    def test_death_keeps_build_and_wallet_and_retries_failed_room(self):
        for target in (6, 7, 8, 9, 10, 13):
            with self.subTest(target=target):
                g = MapGame()
                g.gear.equipment.equip(0, 'guard_knot')
                g.abilities.owned.add('enlarge')
                g.abilities.equip('enlarge')
                g.enter_room(4)
                g.enter_room(target, weapon='giant')
                g.rewards.gold, g.rewards.jade = 80, 12
                g.cleared_rooms = set(range(target))
                g.abilities.giant_remaining = 4
                g.projectiles.append(Spiritfire(Monster('ember',800,120)))
                g.player.hp = 0
                g.update(.02)
                finish_life(g)
                self.assertEqual(g.room_index, 4)
                self.assertEqual(g.player.hp, 115)
                self.assertEqual(g.player.weapon, 'giant')
                self.assertEqual(g.gear.equipment.slots[0], 'guard_knot')
                self.assertEqual(g.abilities.equipped, 'enlarge')
                self.assertEqual(g.abilities.giant_remaining, 0)
                self.assertEqual((g.rewards.gold,g.rewards.jade),(80,12))
                self.assertFalse(g.projectiles or g.inputs.pressed or g.inputs.held)
                exit_shop(g)
                self.assertEqual(g.room_index, target)
                self.assertTrue(g.boss or g.enemies)
                self.assertFalse(g.revive_available)
                g.player.hp = 0
                g.update(.02)
                self.assertTrue(g.run_dead)
                self.assertEqual((g.rewards.gold,g.rewards.jade),(0,12))
                self.assertEqual(g.gear.equipment.slots,[None]*9)

    def test_real_combat_death_starts_animation_then_revives(self):
        g = MapGame()
        g.enter_room(4)
        g.enter_room(7)
        actor = g.enemies[0]
        actor.facing = -1
        g.player.x, g.player.y = actor.x-50, actor.y
        g.player.hp = 1
        actor.attack = Attack(actor,actor.spec.attack)
        actor.attack.elapsed = actor.spec.attack.startup
        g.update(.02)
        self.assertEqual(g.life.state,'dying')
        self.assertEqual(g.room_index,7)
        finish_life(g)
        self.assertEqual(g.room_index,4)
        self.assertEqual(g.player.hp,g.player.max_hp)

    def test_retry_respawns_and_pays_duplicate_currency(self):
        g = MapGame()
        g.enter_room(4)
        g.enter_room(7)
        for attempt in range(2):
            actor = g.enemies[0]
            actor.hp = 0
            actor.on_combat_hit()
            for _ in range(120):
                g.update(1/60)
            self.assertEqual((g.rewards.gold,g.rewards.jade),(5*(attempt+1),attempt+1))
            if attempt == 0:
                g.player.hp = 0
                g.update(.01)
                exit_shop(g)
                self.assertEqual(g.room_index,7)
                self.assertIsNot(g.enemies[0],actor)

    def test_manual_restart_is_new_run_not_revive(self):
        g = MapGame()
        g.enter_room(4)
        g.enter_room(6)
        g.player.hp = 0
        g.inputs.pressed = {sdl2.SDLK_r}
        g.update(.01)
        self.assertEqual(g.room_index,0)
        self.assertFalse(g.revive_available)
        self.assertIsNone(g.saved_room)
        g.enter_room(4)
        self.assertTrue(g.revive_available)

    def test_before_shop_death_ends_run(self):
        g = MapGame()
        g.player.hp = 0
        g.update(.01)
        self.assertTrue(g.run_dead)
        self.assertFalse(g.revive_available)
