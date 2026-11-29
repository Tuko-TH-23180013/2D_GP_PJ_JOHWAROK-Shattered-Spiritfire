"""전투 HUD/TAB 스킬 호버 실제 SDL 시연. 안전방/보유 상태는 fixture."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame,poll_events
from equipment_ui import skill_slots,hovered_skill
from tools.demo_combat_skills import event
from tools.demo_pause import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    present=p2d.update_canvas
    try:
        p2d.update_canvas=lambda:None
        g.enter_room(4)
        g.player.x=520
        g.abilities.owned={'enlarge','blink'}
        g.abilities.equip('enlarge')
        for tick in range(220):
            if tick==5:event(sdl2.SDLK_a,True)
            if tick==6:event(sdl2.SDLK_a,False)
            if tick==60:event(sdl2.SDLK_s,True)
            if tick==90:event(sdl2.SDLK_s,False)
            if tick==115:event(sdl2.SDLK_TAB,True)
            if tick==116:event(sdl2.SDLK_TAB,False)
            g.inputs.collect(poll_events())
            if tick in (138,163):
                key='A' if tick==138 else 'S'
                rect=dict(skill_slots())[key]
                e=sdl2.SDL_Event();e.type=sdl2.SDL_MOUSEMOTION
                e.motion.x=round((rect[0]+rect[2])/2)
                e.motion.y=719-round((rect[1]+rect[3])/2+g.gear.menu.offset)
                g.inputs.collect([e])
                assert hovered_skill(g)==key
            if tick==190:
                g.player.weapon='giant'  # 미구현 폼 표시 fixture.
            g.update(1/60)
            g.draw()
            for frame,name in ((45,'hud'),(85,'charge'),(150,'tab-a'),(175,'tab-s'),(205,'tab-giant')):
                if tick==frame:
                    capture('johwarok-skill-ui-'+name+'.png')
            if tick==137:
                frozen=(g.elapsed,g.player.skills.a_cooldown,g.player.skills.s_recharge,
                        g.player.skills.s_charges,g.gear.menu.selected)
            if tick==185:
                assert frozen==(g.elapsed,g.player.skills.a_cooldown,g.player.skills.s_recharge,
                                g.player.skills.s_charges,g.gear.menu.selected)
            present()
            p2d.delay(.016)
        print('PASS: SDL A/S HUD / Tab hover A,S / timer freeze / giant placeholder',flush=True)
    finally:
        p2d.update_canvas=present
        g.release_assets()
        p2d.close_canvas()


if __name__=='__main__':main()
