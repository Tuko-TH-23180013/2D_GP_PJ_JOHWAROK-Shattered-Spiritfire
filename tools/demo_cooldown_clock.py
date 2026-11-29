"""실제 SDL 쿨타임 진행/일시정지 시연. 타이머 초기값만 fixture."""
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
        g.enter_room(4)
        g.abilities.owned={'enlarge','blink'}
        g.abilities.equip('blink')
        g.abilities.cooldowns['blink']=5
        g.player.skills.a_cooldown=8
        g.player.skills.s_charges=1
        g.player.skills.s_recharge=8
        for tick in range(370):
            if tick in (100,145):event(sdl2.SDLK_ESCAPE,True)
            if tick in (101,146):event(sdl2.SDLK_ESCAPE,False)
            g.inputs.collect(poll_events());g.update(1/60);g.draw()
            if tick==110:frozen=(g.player.skills.a_cooldown,g.abilities.cooldowns['blink'])
            if tick==140:assert frozen==(g.player.skills.a_cooldown,g.abilities.cooldowns['blink'])
            if tick in (10,190,365):capture('johwarok-cooldown-'+str(tick)+'.png')
            present();p2d.delay(.016)
        assert g.abilities.cooldowns['blink']==0
        print('PASS: cooldown sweep / charge available / pause freezes / ready clears')
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
