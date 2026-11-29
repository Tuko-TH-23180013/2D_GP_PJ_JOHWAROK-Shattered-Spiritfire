import hashlib
from pathlib import Path
import unittest
from Ui.HUD.model import ASSETS, ratio, dash_levels, boss_visible
from player import Player
from settings import DASH_RECHARGE


class HUDTests(unittest.TestCase):
    def test_assets_are_unchanged_supplied_pngs(self):
        source = Path(__file__).resolve().parents[1] / 'UI_DEMO/JOHWAROK_HUD_v0_3/assets'
        supplied={p.stem for p in source.glob('*.png')}
        self.assertTrue(supplied <= set(ASSETS))
        for name in supplied:
            path=ASSETS[name]
            self.assertEqual(hashlib.sha256(path.read_bytes()).digest(),
                             hashlib.sha256((source / (name + '.png')).read_bytes()).digest())

    def test_meter_values_clamp(self):
        for value, maximum, expected in ((0, 100, 0), (50, 100, .5), (120, 100, 1), (-2, 100, 0), (1, 0, 0)):
            self.assertEqual(ratio(value, maximum), expected)

    def test_dash_shows_only_next_charge_recovering(self):
        p = Player()
        self.assertEqual(dash_levels(p), (1, 1))
        p.dash_charges = 0
        p.recharge_remaining = DASH_RECHARGE / 2
        self.assertEqual(dash_levels(p), (.5, 0))
        p.dash_charges = 1
        self.assertEqual(dash_levels(p), (1, .5))

    def test_boss_hidden_on_death_or_inactive(self):
        from main import MapGame
        game = MapGame()
        self.assertFalse(boss_visible(game))
        game.enter_room(5)
        self.assertTrue(boss_visible(game))
        game.boss.hp = 0
        self.assertFalse(boss_visible(game))

    def test_player_render_reads_real_state_without_mutation(self):
        from unittest.mock import Mock, patch
        from types import SimpleNamespace
        from Ui.HUD.play import player as draw_player
        from Ui.HUD.renderer import HUD
        hud = HUD.__new__(HUD)
        hud.asset = Mock()
        hud.text = Mock()
        hud.meter = Mock()
        hud.small = Mock()
        hud.images = {'dash_ready': Mock(w=36, h=45)}
        p = Player()
        p.hp = 37
        p.weapon = 'giant'
        p.switch_queued = True
        p.dash_charges = 1
        p.recharge_remaining = DASH_RECHARGE / 2
        before = vars(p).copy()
        game=SimpleNamespace(player=p,visuals=SimpleNamespace(motion_images={'basic':Mock(h=1254)}))
        with patch('pico2d.pico2d.draw_rectangle'):
            draw_player(hud,game)
        self.assertEqual(vars(p), before)
        hud.asset.assert_any_call('portrait_giant',64,91,92,92)
        p.weapon='basic'
        hud.asset.reset_mock()
        with patch('pico2d.pico2d.draw_rectangle'):
            draw_player(hud,game)
        hud.asset.assert_any_call('portrait_basic',64,91,92,92)
        hud.asset.assert_any_call('weapon_heavy', 458, 52, 30, 30)
        hud.asset.assert_any_call('weapon_basic', 418, 52, 30, 30)
        hud.meter.assert_any_call('meter_hp', 130, 49, 251, 18, .37)

    def test_boss_render_reads_hp_stagger_and_hides_on_death(self):
        from unittest.mock import Mock
        from Ui.HUD.renderer import HUD
        from main import MapGame
        hud = HUD.__new__(HUD)
        hud.asset, hud.text, hud.meter = Mock(), Mock(), Mock()
        hud.small, hud.title = Mock(), Mock()
        game = MapGame()
        for index in (5, 10):
            game.enter_room(index)
            game.boss.hp = game.boss.max_hp / 2
            game.boss.stagger = game.boss.stagger_limit / 4
            before = vars(game.boss).copy()
            hud.draw_boss(game)
            self.assertEqual(vars(game.boss), before)
            hud.meter.assert_any_call('meter_boss', 346, 663, 586, 10, .5)
            hud.meter.assert_any_call('meter_stagger', 397, 632, 484, 5, .25)
            hud.asset.reset_mock()
            game.boss.hp = 0
            hud.draw_boss(game)
            hud.asset.assert_not_called()

    def test_location_and_save_notice_follow_current_room(self):
        from unittest.mock import Mock, patch
        from Ui.HUD.renderer import HUD
        from main import MapGame
        hud = HUD.__new__(HUD)
        hud.asset, hud.text, hud.small = Mock(), Mock(), Mock()
        game = MapGame()
        with patch('Ui.HUD.renderer.p2d.draw_rectangle'), patch('Ui.HUD.renderer.p2d.draw_line'):
            hud.draw_location(game)
            self.assertTrue(any('장승마을 움푹마당' in call.args for call in hud.text.call_args_list))
            game.enter_room(4)
            game.checkpoint.active = True
            before = vars(game).copy()
            hud.text.reset_mock()
            hud.draw_location(game)
            self.assertTrue(any('지역 부활 1회 · 포탈 F 이동' in call.args for call in hud.text.call_args_list))
            self.assertEqual(vars(game), before)

    def test_text_uses_english_when_korean_font_unavailable(self):
        from unittest.mock import Mock
        from Ui.HUD.renderer import HUD
        hud = HUD.__new__(HUD)
        hud.font = Mock()
        hud.korean = False
        hud.text_cache=Mock()
        hud.text(10, 20, '장승마을', 'Jangseung village')
        self.assertEqual(hud.text_cache.draw.call_args.args[1], 'Jangseung village')

    def test_encounter_hud_distinguishes_travel_from_final_clear(self):
        from unittest.mock import Mock, patch
        from Ui.HUD.renderer import HUD
        from main import MapGame
        hud = HUD.__new__(HUD)
        hud.asset, hud.text, hud.small = Mock(), Mock(), Mock()
        game = MapGame()
        with patch('Ui.HUD.renderer.p2d.draw_rectangle'), patch('Ui.HUD.renderer.p2d.draw_line'):
            hud.draw_location(game)
            self.assertTrue(any(f'남은 적 {len(game.enemies)} · 출구 잠김' in c.args for c in hud.text.call_args_list))
            for enemy in game.enemies:
                enemy.hp = 0
                enemy.on_combat_hit()
            for _ in range(120):
                game.update(1 / 60)
            hud.text.reset_mock()
            hud.draw_location(game)
            self.assertTrue(game.room_clear)
            self.assertTrue(any('포탈 앞 보상을 모두 획득하세요' in c.args for c in hud.text.call_args_list))
