"""두 폼 실제 게임 업데이트로 대기/달리기/대시/2단 점프 시연."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame
from motion_visual import frame
from tools.check_monster_maps import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    game = MapGame()
    present = p2d.update_canvas
    try:
        p2d.update_canvas = lambda: None
        for weapon in ('basic','giant'):
            game.enter_room(3)
            game.player.weapon = weapon  # 시작 폼/위치 fixture
            game.player.x = 380
            seen = set()
            for tick in range(360):
                if any(e.type == sdl2.SDL_QUIT for e in p2d.get_events()):
                    return
                game.inputs.collect([])
                if 65 <= tick < 110:
                    game.inputs.held = {sdl2.SDLK_RIGHT}
                elif 290 <= tick < 330:
                    game.inputs.held = {sdl2.SDLK_LEFT}
                else:
                    game.inputs.held.clear()
                if tick in (115,245,330):
                    game.inputs.pressed.add(sdl2.SDLK_z)
                if tick in (195,215):
                    game.inputs.pressed.add(sdl2.SDLK_c)
                game.update(1/60)
                game.draw()
                if tick in (121,251,336):
                    capture(f'johwarok-dash-{weapon}-{tick}.png')
                index = frame(game.player,game.hero_animation)
                if index not in seen:
                    seen.add(index)
                    capture(f'johwarok-motion-{weapon}-{index}.png')
                present()
                p2d.delay(.016)
            assert {0,1,5,6,7,8,*range(9,18)} <= seen, (weapon,seen)
            print('PASS:',weapon,'idle/dash/jump + all 9 running frames')
    finally:
        p2d.update_canvas = present
        game.release_assets()
        p2d.close_canvas()


if __name__ == '__main__':
    main()
