"""Visible SDL equipment demo; inventory and safe-room setup are fixtures."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame
from equipment_ui import buttons
from tools.check_monster_maps import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    present=p2d.update_canvas
    p2d.update_canvas=lambda:None
    def frames(count,shot=None):
        for i in range(count):
            p2d.get_events()
            g.inputs.collect([])
            g.update(1/60)
            g.draw()
            if shot and i==count-1:
                capture(shot)
            present()
            p2d.delay(.016)
    def tab():
        e=sdl2.SDL_Event();e.type=sdl2.SDL_KEYDOWN;e.key.keysym.sym=sdl2.SDLK_TAB
        g.inputs.collect([e]);g.update(1/60)
        e.type=sdl2.SDL_KEYUP
        g.inputs.collect([e])
    def click(action):
        rect=next(r for a,r,_,_ in buttons(g) if a==action)
        e=sdl2.SDL_Event();e.type=sdl2.SDL_MOUSEBUTTONDOWN;e.button.button=sdl2.SDL_BUTTON_LEFT
        e.button.x=int((rect[0]+rect[2])/2)
        e.button.y=719-int((rect[1]+rect[3])/2+g.gear.menu.offset)
        g.inputs.collect([e]);g.update(1/60)
    try:
        g.gear.equipment.slots[:]=['fang','red_knot','mirror','guard_knot']
        g.player.refresh_stats()
        g.abilities.owned={'enlarge','blink'};g.abilities.equip('enlarge')
        g.abilities.cooldowns['blink']=3
        before=g.elapsed,g.player.x,g.player.y,g.abilities.cooldowns.copy()
        tab();frames(4,'johwarok-tab-opening.png')
        frames(30,'johwarok-tab-equipment.png')
        assert before==(g.elapsed,g.player.x,g.player.y,g.abilities.cooldowns)
        drop=g.gear.add_drop('stone',g.player);g.gear.take(drop,g.player)
        click('slot:0');frames(15,'johwarok-tab-comparison.png')
        click('apply');frames(5,'johwarok-tab-changed.png')
        assert drop.consumed and g.gear.equipment.slots[0]=='stone'
        tab();frames(3,'johwarok-tab-closing.png')
        tab();frames(20)
        assert g.gear.open
        tab();frames(12)
        assert not g.gear.open and g.gear.menu.progress==0
        g.enter_room(4,hp=70)
        tab();frames(20)
        click('form:giant');click('ability:blink')
        frames(20,'johwarok-tab-giant.png')
        assert g.player.weapon=='giant' and g.abilities.equipped=='blink'
        g.player.hp=0  # Lifecycle fixture: no stale menu over death animation.
        frames(2)
        assert not g.gear.open and g.gear.menu.progress==0
        g.restart();frames(2)
        assert g.gear.menu.progress==0
        print('PASS SDL Tab animation / pause / comparison / replacement / reopen / safe form / death / restart')
    finally:
        p2d.update_canvas=present
        g.release_assets()
        p2d.close_canvas()


if __name__=='__main__':main()
