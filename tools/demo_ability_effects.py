"""Actual ability activation and rendering with owned-ability/position fixtures."""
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
    try:
        for kind in (('blink',) if '--blink' in sys.argv else ('enlarge',)):
            for direction in ((1,0),(1,1),(0,-1)) if kind=='blink' else ((0,0),):
                g.enter_room(0)
                g.player.x,g.player.y=950,380
                g.abilities.owned.add(kind)
                g.abilities.equip(kind)
                g.abilities.cooldowns[kind]=0
                g.abilities.giant_remaining=0
                g.player.refresh_stats()
                g.inputs.held=({sdl2.SDLK_RIGHT} if direction[0] else set())|({sdl2.SDLK_UP} if direction[1]>0 else {sdl2.SDLK_DOWN} if direction[1]<0 else set())
                g.inputs.pressed={sdl2.SDLK_LSHIFT}
                g.update(1/60)
                g.inputs.pressed.clear()
                g.inputs.held.clear()
                assert g.abilities.effects
                for tick in range(60):
                    p2d.get_events()
                    g.player.hp=g.player.max_hp
                    g.draw()
                    if tick in (5,16): capture(f'johwarok-{kind}-fx-{direction[0]}-{direction[1]}-{tick}.png')
                    g.update(1/60)
                assert not g.abilities.effects
                print('PASS: ability effect',kind,direction,flush=True)
    finally:
        g.release_assets()
        p2d.close_canvas()

if __name__=='__main__': main()
