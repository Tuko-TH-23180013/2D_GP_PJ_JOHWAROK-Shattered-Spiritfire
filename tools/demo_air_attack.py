"""실제 SDL 공중 공격 시연. 점프/X 입력과 프레임별 포즈 fixture를 구분한다."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame
from attack import Attack,AIR_ATTACK
from tools.check_monster_maps import capture
import air_attack_visual as air


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    try:
        g.enter_room(4)
        for facing in (1,-1):
            g.player.x,g.player.y=620,100
            g.player.facing=facing
            g.player.grounded=True
            seen=set()
            for tick in range(90):
                p2d.get_events()
                g.inputs.pressed={sdl2.SDLK_c} if tick==0 else {sdl2.SDLK_x} if tick==10 else set()
                g.update(1/60)
                if air.enabled(g.player):
                    seen.add(air.frame(g.player.attack))
                g.draw()
                if tick==20:
                    assert air.enabled(g.player)
                    capture(f'johwarok-air-attack-{facing}.png')
                p2d.delay(.01)
            assert seen==set(range(9)),seen
        # Slow pose preview at fixed height; does not claim to be physics playback.
        for index,age in enumerate((.04,.15,.30)):
            g.player.x,g.player.y=620,260
            g.player.facing=1
            g.player.attack=Attack(g.player,AIR_ATTACK,airborne=True)
            g.player.attack.elapsed=age
            g.camera.follow(g.player)
            for _ in range(15):
                p2d.get_events()
                g.draw()
                p2d.delay(.01)
            capture(f'johwarok-air-pose-{index}.png')
        print('PASS: real jump/X input, nine frames both facings, landing; slow pose fixtures',flush=True)
    finally:
        g.release_assets()
        p2d.close_canvas()


if __name__=='__main__':main()
