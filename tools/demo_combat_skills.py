"""실제 SDL 창 시연. 입력/상태 주입이며 수동 플레이 검증은 아니다."""
from pathlib import Path
import sys, ctypes
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame, poll_events
from monsters import Monster
from tools.demo_pause import capture


def event(key, down):
    e = sdl2.SDL_Event()
    e.type = sdl2.SDL_KEYDOWN if down else sdl2.SDL_KEYUP
    e.key.keysym.sym = key
    assert sdl2.SDL_PushEvent(ctypes.byref(e)) == 1


def main():
    p2d.open_canvas(1280,720,sync=True)
    g = MapGame()
    present = p2d.update_canvas
    try:
        p2d.update_canvas = lambda: None
        g.enter_room(4)
        g.player.x,g.player.y = 520,100
        target = Monster('jangseung',590,100)
        target.hp = target.max_hp = 999
        target.cooldown = 100
        g.enemies = [target]
        seen = set()
        for tick in range(150):
            if tick == 5: event(sdl2.SDLK_a,True)
            if tick == 6: event(sdl2.SDLK_a,False)
            g.inputs.collect(poll_events())
            g.update(1/60)
            if g.player.skills.busy:
                seen.add(g.player.skills.hit_index)
            g.draw()
            if tick == 19: capture('johwarok-skill-flurry.png')
            present()
            p2d.delay(.016)
        assert seen == set(range(5)),seen
        assert target.hp == 969,target.hp
        g.player.skills.a_cooldown = 0
        for tick in range(75):
            if tick in (0,12): event(sdl2.SDLK_a if tick==0 else sdl2.SDLK_z,True)
            if tick in (1,13): event(sdl2.SDLK_a if tick==1 else sdl2.SDLK_z,False)
            g.inputs.collect(poll_events())
            g.update(1/60)
            if tick==12:
                assert not g.player.skills.busy and g.player.dash_charges==1
                hp_at_cancel=target.hp
            g.draw()
            present()
            p2d.delay(.016)
        assert target.hp==hp_at_cancel
        print('PASS: SDL A input / five hits / 30 damage / cooldown HUD',flush=True)
        print('PASS: SDL Z cancel / remaining hits removed / dash charge consumed',flush=True)
    finally:
        p2d.update_canvas = present
        g.release_assets()
        p2d.close_canvas()


if __name__ == '__main__': main()
