import unittest
from unittest.mock import Mock

from main import MapGame
from reward_system import RewardSystem, VitalityOrb, heal
from player import Player
from world import World


class CurrencyTests(unittest.TestCase):
    def test_jade_survives_death_restart_and_gold_does_not(self):
        game = MapGame()
        game.rewards.gold, game.rewards.jade = 50, 10
        game.player.hp = 0
        game.update(.01)
        self.assertEqual((game.rewards.gold,game.rewards.jade),(0,10))
        game.restart()
        self.assertEqual((game.rewards.gold,game.rewards.jade),(0,10))
        game.enter_room(6)
        self.assertEqual(game.rewards.jade,10)
        self.assertEqual(MapGame().rewards.jade,0)  # 파일 저장은 후속 범위.

    def test_boss_and_normal_jade_rewards_are_independent(self):
        game = MapGame()
        expected = 0
        for room, amount in ((0,1),(6,10),(13,30)):
            game.enter_room(room)
            actor = game.boss or game.enemies[0]
            if hasattr(actor, "phase_number"):
                actor.phase_number = 2
            actor.hp = 0
            game.update(.01)
            for _ in range(120):
                game.update(1/60)
            expected += amount
            self.assertEqual(game.rewards.jade,expected)

    def test_defeat_once_and_tiers(self):
        game = MapGame()
        expected = 0
        for room, amount in ((0, 5), (6, 50), (13, 150)):
            game.enter_room(room)
            actor = game.boss or game.enemies[0]
            game.update(.01)
            self.assertEqual(game.rewards.gold, expected)
            if hasattr(actor, "phase_number"):
                actor.phase_number = 2
            actor.hp = 0
            actor.on_combat_hit()
            for _ in range(120):
                game.update(1 / 60)
            expected += amount
            self.assertEqual(game.rewards.gold, expected)

    def test_session_wallet_survives_player_replacement(self):
        game = MapGame()
        game.enemies[0].hp = 0
        game.update(.01)
        self.assertEqual(game.rewards.gold, 0)
        game.enter_room(4)
        self.assertEqual(game.rewards.gold, 5)
        game.saved_room = 4
        game.restart()
        self.assertEqual(game.rewards.gold, 0)
        self.assertEqual(MapGame().rewards.gold, 0)


class HealingTests(unittest.TestCase):
    def test_drop_probability_boundary_and_once(self):
        for roll, count in ((0, 1), (.2499, 1), (.25, 0), (.99, 0)):
            game = MapGame()
            game.rewards = RewardSystem(Mock(random=Mock(return_value=roll)))
            game.enemies[0].hp = 0
            for _ in range(5):
                game.update(.01)
            self.assertEqual(len(game.rewards.orbs), count)
            game.rewards.rng.random.assert_called_once()

    def test_orb_falls_and_pickup_clamps_without_reviving(self):
        player, world = Player(100, 100), World()
        orb = VitalityOrb(100, 300)
        for _ in range(240):
            self.assertFalse(orb.update(1 / 240, world, player))
        self.assertEqual(orb.y, 100)
        player.hp = 0
        self.assertFalse(orb.update(.01, world, player))
        self.assertEqual(player.hp, 0)
        player.hp = 93
        self.assertTrue(orb.update(.01, world, player))
        self.assertEqual(player.hp, 100)

    def test_pickup_removed_and_room_transition_clears_drops(self):
        game = MapGame()
        game.player.hp = 30
        game.rewards.orbs = [VitalityOrb(game.player.x, game.player.y)]
        game.update(.02)
        self.assertEqual(game.player.hp, 50)
        self.assertFalse(game.rewards.orbs)
        game.rewards.orbs = [VitalityOrb(600, 100)]
        game.enter_room(2, game.player.hp)
        self.assertFalse(game.rewards.orbs)
        self.assertEqual(game.player.hp, 50)

    def test_boss_heals_once_before_victory(self):
        for room, expected in ((6, 70), (13, 100)):
            game = MapGame()
            game.enter_room(room, hp=30)
            if hasattr(game.boss, "phase_number"):
                game.boss.phase_number = 2
            game.boss.hp = 0
            game.boss.on_combat_hit()
            game.update(.01)
            self.assertEqual(game.player.hp, expected)
            self.assertFalse(game.rewards.orbs)
            game.player.hp -= 5
            from sacred_tree import DEPARTURE_SECONDS
            for _ in range(round(DEPARTURE_SECONDS*60)+1 if room==13 else 120):
                game.update(1 / 60)
            self.assertEqual(game.player.hp, expected - 5)
            self.assertEqual(game.victory, room == 13)

    def test_heal_preserves_combat_timers_and_does_not_revive(self):
        player = Player()
        player.hp = 99
        player.hurt_invulnerability = .3
        self.assertEqual(heal(player, 40), 1)
        self.assertEqual(player.hurt_invulnerability, .3)
        player.hp = 0
        self.assertEqual(heal(player, 100), 0)
