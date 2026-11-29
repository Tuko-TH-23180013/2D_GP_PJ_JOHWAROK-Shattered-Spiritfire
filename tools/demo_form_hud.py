"""폼 전환 키와 능력 선택 fixture를 사용하는 실제 SDL HUD 시연."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame,poll_events
from tools.demo_combat_skills import event
from tools.demo_pause import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    present=p2d.update_canvas
    try:
        p2d.update_canvas=lambda:None
        g.enter_room(4)
        g.abilities.owned={'enlarge','blink'}
        g.abilities.equip('enlarge')
        for tick in range(220):
            if tick in (55,130):event(sdl2.SDLK_SPACE,True)
            if tick in (56,131):event(sdl2.SDLK_SPACE,False)
            if tick==110:g.abilities.equip('blink')
            if tick==170:event(sdl2.SDLK_TAB,True)
            if tick==171:event(sdl2.SDLK_TAB,False)
            g.inputs.collect(poll_events())
            g.update(1/60)
            g.draw()
            for frame,name,weapon in ((35,'basic','basic'),(90,'giant','giant'),
                                      (155,'basic-blink','basic'),(205,'tab','basic')):
                if tick==frame:
                    assert g.player.weapon==weapon,(tick,g.player.weapon)
                    capture('johwarok-form-hud-'+name+'.png')
            present()
            p2d.delay(.016)
        print('PASS: Space basic -> giant -> basic / enlarge and blink / TAB icons',flush=True)
    finally:
        p2d.update_canvas=present
        g.release_assets()
        p2d.close_canvas()


if __name__=='__main__':main()
