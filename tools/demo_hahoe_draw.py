"""실제 SDL 발도 시연. 배치/대기시간 fixture, 공격은 실제 AI와 충돌 사용."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame,poll_events
from tools.demo_pause import capture
from tools.demo_combat_skills import event


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame();present=p2d.update_canvas
    try:
        p2d.update_canvas=lambda:None
        for case in ('natural','jump','wall','cancel'):
            g.enter_room(5);g.player.x=700;g.player.y=100;g.player.grounded=True
            g.boss.x=1000;g.boss.cooldown=0
            if case!='natural':g.boss.draw_cooldown=0
            if case=='wall':g.boss.x=1450;g.player.x=1520
            seen=set();started=False;jumped=False;cancelled=False;initial_hp=None
            for tick in range(950):
                a=g.boss.attack
                if a and g.boss.pattern=='DRAW':
                    if not started:initial_hp=g.player.hp
                    started=True
                    if case=='jump' and a.elapsed>.87 and not jumped:
                        event(sdl2.SDLK_c,True);jumped=True
                    else:event(sdl2.SDLK_c,False)
                    if case=='cancel' and a.elapsed>.4 and not cancelled:
                        g.boss.stagger_remaining=2;g.boss.on_combat_hit();cancelled=True
                g.inputs.collect(poll_events());g.update(1/60);g.draw()
                if started and g.boss.state not in seen and g.boss.state in ('STARTUP','ACTIVE','RECOVERY','DOWN'):
                    capture('johwarok-hahoe-draw-'+case+'-'+g.boss.state+'.png')
                    seen.add(g.boss.state)
                current=g.boss.attack
                if current and g.boss.pattern=='DRAW':
                    for label,phase,threshold in (('READY','STARTUP',.75),('CUT','ACTIVE',1.10)):
                        if label not in seen and current.phase==phase and current.elapsed>threshold:
                            capture('johwarok-hahoe-draw-'+case+'-'+label+'.png');seen.add(label)
                present();p2d.delay(.016)
                if started and g.boss.attack is None:break
            assert started,(case,'never started')
            if case=='cancel':assert cancelled and g.boss.state=='DOWN'
            else:
                assert 'ACTIVE' in seen and 'RECOVERY' in seen,(case,seen)
                if case=='jump':assert g.player.hp==initial_hp,(g.player.hp,initial_hp)
                else:assert g.player.hp==initial_hp-24,(case,g.player.hp,initial_hp)
                if case=='wall':assert g.boss.x+g.boss.width<=1600
            print('PASS',case,seen,flush=True)
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
