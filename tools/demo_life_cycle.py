"""실제 SDL 사망→상점 부활→재도전→최종 사망. HP/위치는 시연용 주입."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame
from tests.test_shop_revive import exit_shop
from tools.check_monster_maps import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    try:
        for weapon,facing in (('basic',1),('giant',-1)):
            g.restart()
            g.enter_room(4)
            g.enter_room(7,weapon=weapon)
            g.player.x,g.player.y=720,310
            g.player.facing=facing
            g.player.hp=0
            g.update(.01)
            captured=set()
            for tick in range(230):
                p2d.get_events()
                g.update(1/60)
                g.draw()
                if g.life:
                    key=(g.life.state,g.life.frame)
                    if key not in captured and g.life.frame in (1,4,6,7,8):
                        capture(f'johwarok-life-{weapon}-{key[0]}-{key[1]}.png')
                        captured.add(key)
                p2d.delay(.01)
            assert g.room_index==4 and g.life is None and not g.revive_available
            exit_shop(g)
            assert g.room_index==6
            g.player.hp=0
            g.update(.01)
            for _ in range(100):
                p2d.get_events()
                g.update(1/60)
                g.draw()
                p2d.delay(.01)
            assert g.life.state=='dead' and g.life.frame==4
            capture(f'johwarok-life-{weapon}-final.png')
        print('PASS: basic/giant, mirrored, air fall, death/revive/retry/final club-only hold',flush=True)
    finally:
        g.release_assets()
        p2d.close_canvas()


if __name__=='__main__':main()
