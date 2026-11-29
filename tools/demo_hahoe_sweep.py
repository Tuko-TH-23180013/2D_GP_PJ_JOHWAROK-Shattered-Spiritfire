"""실제 SDL 반월 시연. 위치/예약/벽/다운은 fixture, 피해와 점프는 실제 루프."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame,poll_events
from world import Rect
from tools.demo_pause import capture
from tools.demo_combat_skills import event


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame();present=p2d.update_canvas
    try:
        p2d.update_canvas=lambda:None
        for case in ('front','back','jump','retreat','wall','cancel','wave_left','wave_right'):
            g.enter_room(5);g.player.x=820;g.player.y=100;g.player.grounded=True
            g.boss.x=700;g.boss.cooldown=g.boss.draw_cooldown=0;g.boss.next_skill='SWEEP'
            if case=='wall':
                g.world.solids.append(Rect(800,100,820,300));g.player.x=840
            if case.startswith('wave_'):
                g.boss.begin_sweep(g.world)
                g.player.x=350 if case=='wave_left' else 1100
            seen=set();started=False;jumped=False;cancelled=False
            event(sdl2.SDLK_RIGHT,case=='retreat')
            for tick in range(200):
                a=g.boss.attack
                if a and g.boss.pattern=='SWEEP':
                    started=True
                    if case=='back' and tick==20:g.player.x=610
                    if case=='jump' and a.elapsed>.75 and not jumped:
                        event(sdl2.SDLK_c,True);jumped=True
                    else:event(sdl2.SDLK_c,False)
                    if case=='cancel' and a.elapsed>.4 and not cancelled:
                        g.boss.stagger_remaining=2;g.boss.on_combat_hit();cancelled=True
                g.inputs.collect(poll_events());g.update(1/60);g.draw()
                a=g.boss.attack
                if a and g.boss.pattern=='SWEEP':
                    for label,phase,threshold in (('READY','STARTUP',.75),('CUT','ACTIVE',1.04),('RECOVERY','RECOVERY',1.25)):
                        if label not in seen and a.phase==phase and a.elapsed>threshold:
                            capture('johwarok-hahoe-sweep-'+case+'-'+label+'.png');seen.add(label)
                    if 'WAVES' not in seen and a.elapsed>1.45 and g.projectiles:
                        capture('johwarok-hahoe-sweep-'+case+'-WAVES.png');seen.add('WAVES')
                present();p2d.delay(.016)
                if started and g.boss.attack is None:break
            event(sdl2.SDLK_RIGHT,False);event(sdl2.SDLK_c,False)
            assert started
            if case in ('front','back','wave_left','wave_right'):assert g.player.hp==74,(case,g.player.hp)
            else:assert g.player.hp==100,(case,g.player.hp)
            if case=='cancel':assert g.boss.state=='DOWN'
            else:assert {'READY','CUT','RECOVERY'}<=seen,(case,seen)
            assert g.boss.x==700
            assert g.boss.next_skill=='DRAW'
            print('PASS',case,'HP',g.player.hp,flush=True)
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
