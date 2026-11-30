"""실제 창에서 전환·공격을 주입하고 Q/창 종료 두 경로를 검사한다."""

import ctypes
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import sdl2
from main import run
from pico2d import pico2d as p2d
from settings import WINDOW_WIDTH, WINDOW_HEIGHT


def check(exit_type):
    def inject(frame):
        if frame in (2, 3, 22, 23):
            event = sdl2.SDL_Event()
            event.type = sdl2.SDL_KEYDOWN if frame in (2, 22) else sdl2.SDL_KEYUP
            event.key.keysym.sym = sdl2.SDLK_SPACE if frame in (2, 3) else sdl2.SDLK_x
            if sdl2.SDL_PushEvent(ctypes.byref(event)) != 1:
                raise RuntimeError("공격 입력 주입 실패")
        if frame == 10:
            width, height = ctypes.c_int(), ctypes.c_int()
            sdl2.SDL_GetWindowSize(p2d.window, ctypes.byref(width), ctypes.byref(height))
            flags = sdl2.SDL_GetWindowFlags(p2d.window)
            assert flags & sdl2.SDL_WINDOW_FULLSCREEN_DESKTOP == sdl2.SDL_WINDOW_FULLSCREEN_DESKTOP
            display = sdl2.SDL_GetWindowDisplayIndex(p2d.window)
            bounds = sdl2.SDL_Rect()
            assert sdl2.SDL_GetDisplayBounds(display, ctypes.byref(bounds)) == 0
            assert (width.value, height.value) == (bounds.w, bounds.h)
            print(f"Borderless desktop: {width.value}x{height.value}")
            sx,sy=ctypes.c_float(),ctypes.c_float()
            sdl2.SDL_RenderGetScale(p2d.renderer,ctypes.byref(sx),ctypes.byref(sy))
            assert sdl2.SDL_GetRendererOutputSize(p2d.renderer,ctypes.byref(width),ctypes.byref(height))==0
            assert round(WINDOW_WIDTH*sx.value)==width.value
            assert round(WINDOW_HEIGHT*sy.value)==height.value
            viewport=sdl2.SDL_Rect()
            sdl2.SDL_RenderGetViewport(p2d.renderer,ctypes.byref(viewport))
            assert (viewport.x,viewport.y)==(0,0)
            from play_mode import desktop_events
            click=sdl2.SDL_Event()
            click.type=sdl2.SDL_MOUSEBUTTONDOWN
            click.button.x,click.button.y=bounds.w//2,bounds.h//2
            assert sdl2.SDL_PushEvent(ctypes.byref(click))==1
            positions=[(e.button.x,e.button.y) for e in desktop_events() if e.type==sdl2.SDL_MOUSEBUTTONDOWN]
            assert (WINDOW_WIDTH//2,WINDOW_HEIGHT//2) in positions
        if frame > 120:
            raise AssertionError("종료 이벤트 처리 실패")
        if frame == 60:
            event = sdl2.SDL_Event()
            event.type = exit_type
            if exit_type == sdl2.SDL_KEYDOWN:
                event.key.keysym.sym = sdl2.SDLK_q
            if sdl2.SDL_PushEvent(ctypes.byref(event)) != 1:
                raise RuntimeError("SDL 이벤트 주입 실패")

    from tools.show_startup import continue_title
    frames = run(frame_hook=inject, startup_hook=continue_title)
    assert frames == 60, f"예상하지 못한 종료 시점: {frames}"
    print(f"PASS: {exit_type=}, {frames=}")


if __name__ == "__main__":
    check(sdl2.SDL_KEYDOWN)
    check(sdl2.SDL_QUIT)
