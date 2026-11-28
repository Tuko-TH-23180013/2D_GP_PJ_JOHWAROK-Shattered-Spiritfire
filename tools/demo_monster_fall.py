"""Actual SDL/AI charge fall with injected attack setup."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame
from monsters import Monster
from attack import Attack
from tools.check_monster_maps import capture

def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    try:
        for kind in ('jige','onggi'):
            g.enter_room(0)
            g.player.x,g.player.y=1300,100
            e=Monster(kind,1245,280)
            g.enemies=[e]
            e.facing=1
            e.attack=Attack(e,e.spec.attack)
            e.attack.elapsed=e.spec.attack.startup
            for tick in range(90):
                p2d.get_events()
                g.player.hp=g.player.max_hp
                g.update(1/60)
                g.draw()
                if tick==25: capture(f'johwarok-fall-{kind}.png')
            assert e.y<280 and e.vy==0,(kind,e.x,e.y)
            print('PASS: attack falls to lower terrain',kind,e.y,flush=True)
    finally:
        g.release_assets()
        p2d.close_canvas()

if __name__=='__main__': main()
