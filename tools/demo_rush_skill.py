"""폭쇄 실제 SDL 키 이벤트 시연. 위치/적은 시연 fixture로 주입한다."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame, poll_events
from monsters import Monster
from combat_skills import CombatSkills
from tools.demo_combat_skills import event
from tools.demo_pause import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    present=p2d.update_canvas
    try:
        p2d.update_canvas=lambda:None
        for scenario in ('tap','charged','air'):
            g.enter_room(4)
            g.player.x,g.player.y=520,100
            g.player.skills=CombatSkills()
            targets=[Monster('jangseung',590,100),Monster('onggi',710,100)]
            for target in targets:
                target.hp=target.max_hp=999
                target.cooldown=100
            g.enemies=targets if scenario!='air' else []
            release_tick=6 if scenario=='tap' else 45
            for tick in range(110):
                if tick==5:event(sdl2.SDLK_s,True)
                if scenario=='air':
                    if tick in (10,25):event(sdl2.SDLK_c,True)
                    if tick in (11,26):event(sdl2.SDLK_c,False)
                    if tick==28:event(sdl2.SDLK_LEFT,True)
                    if tick==35:event(sdl2.SDLK_LEFT,False)
                if tick==release_tick:event(sdl2.SDLK_s,False)
                g.inputs.collect(poll_events())
                g.update(1/60)
                g.draw()
                if tick==release_tick:
                    assert g.player.skills.kind=='rush'
                    origin_y=g.player.y
                    if scenario=='air':assert g.player.jumps_used==2 and g.player.facing==-1
                if tick==release_tick+4:
                    assert abs(g.player.y-origin_y)<1e-6
                    capture('johwarok-skill-'+scenario+'.png')
                if tick==40 and scenario=='charged':
                    assert g.player.skills.charge_ratio==1
                    capture('johwarok-skill-charge-ready.png')
                if tick==release_tick+15 and scenario=='charged':
                    assert all(t.skill_stun_remaining>0 for t in targets)
                    assert all(t.stagger_remaining==0 and t.attack is None for t in targets)
                    capture('johwarok-skill-stun.png')
                if tick==release_tick+4 and scenario=='tap':
                    assert all(t.skill_stun_remaining==0 for t in targets)
                present()
                p2d.delay(.016)
            if scenario!='air':
                expected=991 if scenario=='tap' else 969
                assert all(t.hp==expected for t in targets),[t.hp for t in targets]
                assert abs(g.player.x-670)<1e-6
            assert not g.player.skills.busy
            print('PASS:',scenario,'SDL S press/release, dedicated sprite/effect/HUD, motion/damage',flush=True)
    finally:
        p2d.update_canvas=present
        g.release_assets()
        p2d.close_canvas()


if __name__=='__main__':main()
