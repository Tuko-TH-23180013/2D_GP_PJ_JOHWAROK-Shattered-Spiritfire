"""Real SDL cursor visibility query; menu setup is an explicit fixture."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame
from reward_chest import RewardChest

def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    try:
        sdl2.SDL_RaiseWindow(p2d.window)
        sdl2.SDL_WarpMouseInWindow(p2d.window,640,360)
        for _ in range(10):p2d.get_events();p2d.delay(.01)
        assert sdl2.SDL_GetWindowFlags(p2d.window)&sdl2.SDL_WINDOW_MOUSE_FOCUS
        def check(name,shown):
            for _ in range(12):p2d.get_events();g.draw()
            assert sdl2.SDL_ShowCursor(sdl2.SDL_QUERY)==int(shown),name
            print('PASS',name,shown,flush=True)
        check('combat',False)
        g.inputs.pressed={sdl2.SDLK_TAB};g.update(.01)
        check('equipment',True)
        g.inputs.pressed={sdl2.SDLK_TAB};g.update(.01)
        g.inputs.pressed=set();g.update(.2)
        check('closed equipment',False)
        g.inputs.pressed=set()
        g.gear.chest_open=RewardChest('ability',('enlarge','blink'),100)
        check('reward choice',True)
        g.inputs.pressed={sdl2.SDLK_TAB};g.update(.01)
        check('closed reward',False)
        g.gear.equipment.slots[:]=['fang']*len(g.gear.equipment.slots)
        g.gear.chest_open=RewardChest('item',('mirror',),100,selected=0)
        g.inputs.pressed=set()
        g.inputs.clicks=[(640,200)]
        g.update(.01)
        g.inputs.clicks=[]
        assert g.gear.open and g.gear.presentation.taking
        check('taking animation before replacement',False)
        g.inputs.pressed=set();g.update(.7)
        check('replacement menu',True)
        g.inputs.pressed={sdl2.SDLK_r};g.update(.01)
        check('restart',False)
    finally:
        g.release_assets()
        assert sdl2.SDL_ShowCursor(sdl2.SDL_QUERY)==sdl2.SDL_ENABLE
        p2d.close_canvas()

if __name__=='__main__':main()
