"""SDL demonstration: no barriers, live enemies, F portal. Position fixtures."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame
from tools.check_monster_maps import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    game = MapGame()
    try:
        for index in (0,1,2,3,6,7,8,9):
            game.enter_room(index)
            assert len(game.enemies) == len(game.stage.spawns)
            game.player.x,game.player.y = 1050,100
            game.inputs.held = {sdl2.SDLK_RIGHT}
            game.inputs.pressed = {sdl2.SDLK_z}
            for _ in range(24):
                p2d.get_events()
                game.update(1/60)
                game.inputs.pressed.clear()
                game.draw()
            assert game.player.x > 1100
            assert not game.room_clear and not game.portal_open
            game.inputs.held.clear()
            game.player.x = game.stage.boss_entrance.left+10
            game.player.y = game.stage.boss_entrance.bottom
            game.player.vy = 0
            game.update(.01)
            game.draw()
            capture(f'johwarok-open-stage-{index}.png')
            p2d.delay(.5)
            game.inputs.pressed = {sdl2.SDLK_f}
            game.update(.01)
            assert game.room_index == index
            print('PASS: barrier crossing and locked unrewarded portal', index, flush=True)
    finally:
        game.release_assets()
        p2d.close_canvas()


if __name__ == '__main__': main()
