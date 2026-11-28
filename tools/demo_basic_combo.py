"""실제 렌더러의 3타/좌우 시연. 포즈·시간을 주입하는 시각 확인 fixture."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame
from attack import Attack, BASIC_COMBO
from tools.check_monster_maps import capture


def main():
    p2d.open_canvas(1280, 720, sync=True)
    game = MapGame()
    present = p2d.update_canvas
    try:
        p2d.update_canvas = lambda: None
        game.enter_room(4)
        game.player.x = 620
        game.player.y = 100
        for facing in (1, -1):
            game.player.facing = facing
            for index, data in enumerate(BASIC_COMBO):
                game.player.attack = Attack(game.player, data, combo_index=index)
                for tick in range(80):
                    p2d.get_events()
                    # 1/2 속도로 준비/판정/회수 포즈 확인. 전투 로직 검사는 단위 테스트.
                    game.player.attack.elapsed = tick / 120
                    game.camera.follow(game.player)
                    game.draw()
                    if tick == round((data.startup + data.active / 2) * 120):
                        capture(f'johwarok-combo-{game.camera.zoom}-{facing}-{index+1}.png')
                    present()
                    p2d.delay(.016)
        for room in (5,10):
            game.enter_room(room)
            game.player.x = 800
            game.camera.follow(game.player)
            game.draw()
            capture(f'johwarok-boss-camera-{room}.png')
            present()
            p2d.delay(1)
        print('PASS: real SDL basic combo 1/2/3, both facings and boss views; visual fixture')
    finally:
        p2d.update_canvas = present
        game.release_assets()
        p2d.close_canvas()


if __name__ == '__main__':
    main()
