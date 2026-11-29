"""Actual game loop: SDL-injected pause, back, cancel and confirmed exit."""
from pathlib import Path
import sys,ctypes
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from main import run
from pico2d import pico2d as p2d
from sdl2.sdlimage import IMG_SavePNG
import tempfile


def capture(name):
    width,height=ctypes.c_int(),ctypes.c_int()
    assert sdl2.SDL_GetRendererOutputSize(p2d.renderer,ctypes.byref(width),ctypes.byref(height))==0
    surface=sdl2.SDL_CreateRGBSurfaceWithFormat(0,width.value,height.value,32,sdl2.SDL_PIXELFORMAT_ARGB8888)
    assert surface
    try:
        assert sdl2.SDL_RenderReadPixels(p2d.renderer,None,sdl2.SDL_PIXELFORMAT_ARGB8888,
            surface.contents.pixels,surface.contents.pitch)==0
        path=Path(tempfile.gettempdir())/name
        assert IMG_SavePNG(surface,str(path).encode('utf-8'))==0
        print('CAPTURE:',path)
    finally:
        sdl2.SDL_FreeSurface(surface)


def inject(frame):
    if frame in (10,20):
        capture('johwarok-pause-menu.png' if frame==10 else 'johwarok-pause-confirm.png')
    e=sdl2.SDL_Event()
    if frame in (5,6,25,26):
        e.type=sdl2.SDL_KEYDOWN if frame in (5,25) else sdl2.SDL_KEYUP
        e.key.keysym.sym=sdl2.SDLK_ESCAPE
    elif frame in (15,35,45,55,70):
        e.type=sdl2.SDL_MOUSEBUTTONDOWN
        e.button.button=sdl2.SDL_BUTTON_LEFT
        x,y=(745,290) if frame==45 else (535,290) if frame==70 else (640,234)
        e.button.x=x;e.button.y=719-y
    else:
        if frame>100:
            raise AssertionError('Confirmed quit did not terminate loop')
        return
    assert sdl2.SDL_PushEvent(ctypes.byref(e))==1


if __name__=='__main__':
    from tools.show_startup import continue_title
    frames=run(frame_hook=inject, startup_hook=continue_title)
    assert frames==71,frames
    print('PASS: ESC menu / quit confirmation / ESC back / No / Yes exits actual loop')
