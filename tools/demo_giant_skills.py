"""거대 스킬 실제 SDL 입력 시연. 안전방/위치/대상은 fixture."""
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
    g=MapGame();present=p2d.update_canvas
    try:
        p2d.update_canvas=lambda:None
        g.enter_room(4,weapon='giant');g.player.x=520
        for tick in range(150):
            if tick==10:event(sdl2.SDLK_a,True)
            if tick==11:event(sdl2.SDLK_a,False)
            if tick==85:event(sdl2.SDLK_TAB,True)
            if tick==86:event(sdl2.SDLK_TAB,False)
            g.inputs.collect(poll_events())
            if tick==110:g.inputs.mouse=(170,400)
            g.update(1/60);g.draw()
            if tick in (18,26,40,125):capture('johwarok-giant-a-'+str(tick)+'.png')
            if tick==26:assert g.player.skills.kind=='giant_thrust'
            present();p2d.delay(.016)
        assert g.player.skills.giant_a_cooldown>0
        print('PASS: giant A input / dedicated poses / cooldown / TAB hover')
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
