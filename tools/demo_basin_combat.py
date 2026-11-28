"""Live AI combat rendering; player position/HP are fixtures, attacks use input."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame
from tools.check_monster_maps import capture

def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    seen_attack=seen_projectile=False
    try:
        for section,pos in enumerate(((970,100),(520,190))):
            g.player.x,g.player.y=pos
            g.player.vy=0
            for tick in range(180):
                p2d.get_events()
                g.player.hp=g.player.max_hp
                g.inputs.pressed={sdl2.SDLK_x} if tick%24==0 else set()
                g.update(1/60)
                seen_attack |= any(e.attack is not None for e in g.enemies)
                seen_projectile |= bool(g.projectiles)
                g.draw()
                if tick in (0,90): capture(f'johwarok-basin-combat-{section}-{tick}.png')
        assert seen_attack and seen_projectile
        print('PASS: live melee attacks and ranged projectiles in basin',flush=True)
    finally:
        g.release_assets()
        p2d.close_canvas()

if __name__=='__main__': main()
