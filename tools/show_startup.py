"""Show the real launch sequence and check that Q exits directly at the title."""
import ctypes
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

import sdl2
from main import run
from tools.demo_pause import capture


def press(key):
    event = sdl2.SDL_Event()
    event.type = sdl2.SDL_KEYDOWN
    event.key.keysym.sym = key
    assert sdl2.SDL_PushEvent(ctypes.byref(event)) == 1


def continue_title(scene,frame):
    if scene=='title' and frame==1:
        press(sdl2.SDLK_RETURN)


if __name__=='__main__':
    def preview(scene,frame):
        if scene=='title' and frame==55:
            capture('johwarok-start-title.png')
            press(sdl2.SDLK_ESCAPE)
        elif scene=='loading':
            capture('johwarok-start-loading.png')

    def home(frame):
        if frame==90:
            capture('johwarok-start-home.png')
            press(sdl2.SDLK_q)

    assert run(home,preview)==90
    def quit_title(scene,frame):
        assert scene=='title'
        if frame==8:
            press(sdl2.SDLK_q)
    assert run(startup_hook=quit_title)==0
