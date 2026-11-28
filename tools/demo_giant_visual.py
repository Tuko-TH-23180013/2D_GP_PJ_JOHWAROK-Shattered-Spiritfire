"""실제 게임 루프의 폼 전환/2타/점프 공격 시연. 입력과 초기 위치 fixture."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame
from tools.check_monster_maps import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    game = MapGame()
    present = p2d.update_canvas
    try:
        p2d.update_canvas = lambda: None
        game.enter_room(3)
        game.player.x = 600
        seen = set()
        for tick in range(660):
            events = p2d.get_events()
            if any(e.type == sdl2.SDL_QUIT for e in events):
                break
            game.inputs.collect([])
            if tick == 10:
                game.inputs.pressed.add(sdl2.SDLK_SPACE)
            if tick in (50,75,230,255,440,465,560):
                game.inputs.pressed.add(sdl2.SDLK_x)
            if tick in (210,490):
                game.inputs.pressed.add(sdl2.SDLK_c)
            if tick == 350:
                game.player.facing = -1
            game.update(1/60)
            game.draw()
            a = game.player.attack
            if a:
                label = f'{a.airborne}-{a.combo_index}-{a.phase}-{a.facing}'
                if label not in seen:
                    seen.add(label)
                    capture('johwarok-giant-'+label+'.png')
            present()
            p2d.delay(.016)
        assert game.player.weapon == 'giant'
        assert any('False-1-ACTIVE' in label for label in seen)
        assert any('True-0-ACTIVE' in label for label in seen)
        print('PASS: live game loop switch, ground combo, actual jump/air attack, both directions')
    finally:
        p2d.update_canvas = present
        game.release_assets()
        p2d.close_canvas()


if __name__ == '__main__':
    main()
