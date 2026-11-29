"""양 폼 지상/공중 평타 접촉 반응. 적 AI 정지는 시연 fixture."""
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
        for weapon in ('basic','giant'):
            for airborne in (False,True):
                g.enter_room(4,weapon=weapon);g.player.x=520
                if airborne:g.player.y=160;g.player.vy=200
                t=Monster('jangseung',575,100);t.hp=t.max_hp=1000;t.update=lambda *args:None
                g.enemies=[t];captured=False
                for tick in range(65):
                    if tick==0:event(sdl2.SDLK_x,True)
                    if tick==1:event(sdl2.SDLK_x,False)
                    g.inputs.collect(poll_events());g.update(1/60);g.draw()
                    if g.player.skills.feedback.normal_hits and not captured:
                        capture(f'johwarok-normal-hit-{weapon}-{airborne}.png');captured=True
                    present();p2d.delay(.016)
                assert captured,(weapon,airborne)
                assert g.player.skills.feedback.stop==0
        print('PASS: both forms ground/air normal hits / no hitstop')
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
