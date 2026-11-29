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
        captured=set()
        for tick in range(350):
            if tick==10:event(sdl2.SDLK_a,True)
            if tick==11:event(sdl2.SDLK_a,False)
            if tick==65:event(sdl2.SDLK_s,True)
            if tick==66:event(sdl2.SDLK_s,False)
            if tick==165:
                g.player.y+=170;g.player.vy=0;g.player.facing=-1
                g.player.skills.giant_s_cooldown=0  # 두 번째 공중 시연 fixture.
                event(sdl2.SDLK_s,True)
            if tick==166:event(sdl2.SDLK_s,False)
            if tick==265:event(sdl2.SDLK_TAB,True)
            if tick==266:event(sdl2.SDLK_TAB,False)
            g.inputs.collect(poll_events())
            if tick==290:g.inputs.mouse=(170,400)
            if tick==320:g.inputs.mouse=(300,400)
            g.update(1/60);g.draw()
            if tick in (18,26,40,305,335):capture('johwarok-giant-ui-'+str(tick)+'.png')
            kind=g.player.skills.kind
            if kind in ('giant_slam_fall','giant_slam_hit'):
                key=kind+('-left' if tick>160 else '-right')
                if key not in captured:
                    capture('johwarok-'+key+'.png');captured.add(key)
            if tick==26:assert g.player.skills.kind=='giant_thrust'
            present();p2d.delay(.016)
        assert len(captured)==4
        assert g.player.skills.giant_s_cooldown>0
        print('PASS: giant A / S ground right + air left / dedicated poses / cooldown / TAB A,S')
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
