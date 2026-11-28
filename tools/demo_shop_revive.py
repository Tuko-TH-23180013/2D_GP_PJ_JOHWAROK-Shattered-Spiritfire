"""Actual SDL presentation; enemies/deaths/positions are injected fixtures."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame
from tests.test_shop_revive import exit_shop,finish_life
from tools.check_monster_maps import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    game = MapGame()
    def show(name):
        for _ in range(30):
            p2d.get_events()
            game.draw()
        capture(name)
    try:
        game.enter_room(3)
        game.player.x = 640
        game.camera.follow(game.player)
        assert game.revive_available
        show('johwarok-shop-revive-ready.png')
        game.enter_room(5)
        game.gear.equipment.equip(0,'guard_knot')
        game.player.refresh_stats()
        for attempt in range(2):
            game.enemies[0].hp = 0
            game.enemies[0].on_combat_hit()
            for _ in range(120):
                game.update(1/60)
            assert game.rewards.gold == 5*(attempt+1)
            if attempt == 0:
                game.player.hp = 0
                game.update(.02)
                finish_life(game)
                assert game.room_index == 3 and game.player.hp == 115
                assert not game.revive_available and game.rewards.gold == 5
                show('johwarok-shop-revived.png')
                exit_shop(game)
                assert game.room_index == 5
        show('johwarok-shop-retry-reward.png')
        game.player.hp = 0
        game.update(.02)
        assert game.run_dead and game.rewards.gold == 0 and game.rewards.jade == 2
        show('johwarok-shop-retry-exhausted.png')
        game.restart()
        assert game.room_index == 0 and not game.revive_available
        print('PASS: automatic entry / revive 115 HP / F retry / duplicate payout / second death / new run',flush=True)
    finally:
        game.release_assets()
        p2d.close_canvas()


if __name__ == '__main__':
    main()
