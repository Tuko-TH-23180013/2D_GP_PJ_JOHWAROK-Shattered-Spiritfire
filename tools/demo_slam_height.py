"""높이가 다른 S 실제 게임 피해 비교. 위치/고정 몬스터는 fixture."""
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
    g=MapGame();present=p2d.update_canvas;damages=[]
    try:
        p2d.update_canvas=lambda:None
        for height in (100,500):
            g.enter_room(4,weapon='giant');g.player.x=520;g.player.y=100+height
            g.player.skills.giant_s_cooldown=0  # 높이별 독립 재시연 fixture.
            target=Monster('jangseung',650,100);target.hp=target.max_hp=1000
            target.update=lambda *args:None;g.enemies=[target];captured=False
            for tick in range(130):
                if tick==0:event(sdl2.SDLK_s,True)
                if tick==1:event(sdl2.SDLK_s,False)
                g.inputs.collect(poll_events());g.update(1/60);g.draw()
                if target.hp<1000 and not captured:
                    capture(f'johwarok-s-height-{height}.png');captured=True
                    damages.append(1000-target.hp)
                    print('HEIGHT',height,'DISTANCE',g.player.attack.fall_distance,'DAMAGE',damages[-1],flush=True)
                present();p2d.delay(.016)
            assert captured
        assert damages==[60,100],damages
        print('PASS: actual S hit damage increases with height and caps')
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
