"""실제 SDL TAB 호버 시연. 소유 능력/폼은 시연용 상태 주입."""
from pathlib import Path
import sys,ctypes
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame,poll_events
from tools.demo_combat_skills import event
from tools.demo_pause import capture
from equipment_ui import hovered_loadout,hovered_skill


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame();present=p2d.update_canvas
    try:
        p2d.update_canvas=lambda:None
        g.enter_room(4);g.abilities.owned.update(('enlarge','blink'))
        event(sdl2.SDLK_TAB,True)
        g.inputs.collect(poll_events());g.update(1/60)
        event(sdl2.SDLK_TAB,False)
        cases=[('basic',170,320,'form:basic'),('basic',300,320,'form:giant'),
               ('basic',170,170,'ability:enlarge'),('basic',300,170,'ability:blink'),
               ('basic',170,400,'A'),('basic',300,400,'S'),
               ('giant',170,400,'A'),('giant',300,400,'S')]
        for weapon,x,y,expected in cases:
            g.player.weapon=weapon
            for tick in range(35):
                e=sdl2.SDL_Event();e.type=sdl2.SDL_MOUSEMOTION
                e.motion.x=x;e.motion.y=719-y
                sdl2.SDL_PushEvent(ctypes.byref(e))
                g.inputs.collect(poll_events());g.update(1/60);g.draw()
                if tick==34:
                    assert (hovered_loadout(g) or hovered_skill(g))==expected
                    capture('johwarok-help-'+weapon+'-'+expected.replace(':','-')+'.png')
                present();p2d.delay(.016)
        print('PASS: eight TAB hover descriptions in actual SDL window')
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
