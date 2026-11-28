"""SDL entry protection demo. Position fixtures, live monster AI."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame
from tools.check_monster_maps import capture

def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    try:
        for index in (0,1,2,3,6,7,8,9):
            g.enter_room(index)
            for _ in range(120):
                p2d.get_events()
                g.update(1/60)
                g.draw()
            assert g.player.spawn_protected and not g.projectiles
            assert all(e.state=='IDLE' and e.attack is None for e in g.enemies)
            capture(f'johwarok-spawn-calm-{index}.png')
            # Move to a real enemy's neighbourhood to verify combat resumes.
            e=g.enemies[0]
            g.player.x,g.player.y=e.x-70,e.y
            for _ in range(10): g.update(1/60)
            assert not g.player.spawn_protected
            assert any(e.attack is not None or e.state=='CHASE' for e in g.enemies)
            g.draw()
            print('PASS: calm entry and released combat',index,flush=True)
    finally:
        g.release_assets()
        p2d.close_canvas()

if __name__=='__main__': main()
