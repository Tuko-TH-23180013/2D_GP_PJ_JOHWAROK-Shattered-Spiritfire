"""실제 SDL 창에서 새 게임과 최종 보스 정산을 시연한다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p
from gamtu import HOME
from main import MapGame, poll_events
from map_route import ROOMS
from tools.demo_pause import capture


def main():
    p.open_canvas(1280, 720, sync=True)
    game = MapGame()
    present = p.update_canvas
    p.update_canvas = lambda: None
    try:
        game.rewards.gold, game.rewards.jade = 55, 9
        for tick in range(580):
            game.inputs.collect(poll_events())
            if game.inputs.quit_requested:
                return
            if tick == 10:
                game.inputs.pressed.add(sdl2.SDLK_ESCAPE)
            if tick == 60:
                game.inputs.clicks = [(640, 415)]
            if tick == 150:
                assert game.room_index == HOME
                assert (game.rewards.gold, game.rewards.jade) == (0, 9)
                game.enter_room(len(ROOMS)-1)
                game.gear.equipment.equip(0, 'fang')
            if tick == 160:
                if hasattr(game.boss, "phase_number"):
                    game.boss.phase_number = 2
                game.boss.hp = 0
                game.boss.on_combat_hit()
            game.update(1/60)
            game.draw()
            if tick in (35, 110, 240, 375):
                capture(f'gamtu-return-{tick}.png')
            present()
            p.delay(.012)
        assert game.room_index == HOME and not any(game.gear.equipment.slots)
        assert (game.rewards.gold, game.rewards.jade) == (0, 39)
        print('PASS new game and final boss return, jade 9 -> 39, empty equipment')
    finally:
        p.update_canvas = present
        game.release_assets()
        p.close_canvas()


if __name__ == '__main__':
    main()
