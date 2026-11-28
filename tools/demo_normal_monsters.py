"""일반 7종 자세/예고 실제 SDL 시연. 상태 주입 fixture이며 수동 전투와 구분."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame
from monsters import Monster, SPECS
from attack import Attack
from tools.check_monster_maps import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    game = MapGame()
    present = p2d.update_canvas
    try:
        p2d.update_canvas = lambda: None
        game.enter_room(3)
        game.player.x = 220
        game.player.y = 100
        game.player.grounded = True
        game.enemies = [Monster(k,320+i*103,120 if k in ('sotdae','ember') else 100)
                        for i,k in enumerate(SPECS)]
        game.camera.x = 180
        for pose in range(9):
            for m in game.enemies:
                m.hp = m.max_hp
                m.hitstun_remaining = 0
                m.attack = None
                m.facing = 1
                m.state = 'CHASE' if pose == 1 else 'IDLE'
                if 2 <= pose <= 5:
                    m.attack = Attack(m,m.spec.attack)
                    m.dive_velocity = (300,-80)
                    d = m.attack.data
                    m.attack.elapsed = {2:d.startup*.2,3:d.startup*.75,
                                        4:d.startup+d.active*.5,5:d.startup+d.active+.02}[pose]
                elif pose == 6:
                    m.hitstun_remaining = .5
                elif pose >= 7:
                    m.hp = 0
                    m.death_age = .1 if pose == 7 else .5
            for tick in range(35):
                p2d.get_events()
                game.draw()
                if tick == 15:
                    capture(f'johwarok-normal-detail-{pose}.png')
                present()
                p2d.delay(.016)
        print('PASS: actual SDL 7 normal monsters x 9 poses, telegraph fixture')
    finally:
        p2d.update_canvas = present
        game.release_assets()
        p2d.close_canvas()


if __name__ == '__main__':
    main()
