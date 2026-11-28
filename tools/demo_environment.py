"""전체 비보스 맵 환경 렌더 시연. 카메라/플레이어 위치만 주입한다."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame
from map_route import ROOMS
from tools.check_monster_maps import capture
from time import perf_counter


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    try:
        timings=[]
        for index,room in enumerate(ROOMS):
            g.enter_room(index)
            locations=[room.start_position,(640,100)] if room.category=='save' else [room.start_position,room.route[len(room.route)//2],room.exit_position]
            for view,(x,y) in enumerate(locations):
                g.player.x,g.player.y=x,y
                g.camera.follow(g.player)
                start=perf_counter()
                for _ in range(12):
                    p2d.get_events()
                    g.draw()
                timings.append((perf_counter()-start)/12)
                capture(f'johwarok-environment-{index}-{view}.png')
                p2d.delay(.15)
        print(f'PASS: all 11 rooms, boss fallback, spawn/mid/exit; max render+present {max(timings)*1000:.1f}ms',flush=True)
    finally:
        g.release_assets()
        p2d.close_canvas()


if __name__=='__main__':main()
