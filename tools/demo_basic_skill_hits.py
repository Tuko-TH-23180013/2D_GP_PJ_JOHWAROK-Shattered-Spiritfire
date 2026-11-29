"""실제 SDL 기본 A/S 명중 이펙트. 고정 몬스터/HP는 시연 fixture."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame,poll_events
from monsters import Monster
from tools.demo_combat_skills import event
from tools.demo_pause import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame();present=p2d.update_canvas
    try:
        p2d.update_canvas=lambda:None
        g.enter_room(4);g.player.x=520
        t=Monster('jangseung',605,100);t.hp=t.max_hp=1000
        t.update=lambda *args:None
        g.enemies=[t];seen=set()
        for tick in range(170):
            if tick==10:event(sdl2.SDLK_a,True)
            if tick==11:event(sdl2.SDLK_a,False)
            if tick==80:event(sdl2.SDLK_s,True)
            if tick==100:event(sdl2.SDLK_s,False)
            g.inputs.collect(poll_events());g.update(1/60);g.draw()
            for _,_,_,kind,_ in g.player.skills.feedback.basic_hits:
                if kind not in seen:
                    capture('johwarok-basic-hit-'+kind+'.png');seen.add(kind)
            present();p2d.delay(.016)
        assert seen=={'flurry','rush'}
        assert g.player.skills.feedback.stop==0
        print('PASS: basic A/S actual hits / small effects / no extra hitstop')
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
