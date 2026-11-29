"""Entry screens shown before constructing the game and its sprite resources."""
from math import sin
from pathlib import Path
from time import perf_counter

import sdl2
from pico2d import pico2d as p
from settings import WINDOW_WIDTH, WINDOW_HEIGHT
from Ui.HUD.typography import UIFont, font_source
from Ui.HUD.text_cache import TextCache

ROOT = Path(__file__).resolve().parent / 'Ui' / 'Loading'


def draw_background(image):
    p.clear_canvas()
    image.draw(WINDOW_WIDTH/2, WINDOW_HEIGHT/2, WINDOW_WIDTH, WINDOW_HEIGHT)


def wait_for_start(poll, hook=None):
    title = p.load_image(str(ROOT/'main_title_concept.png'))
    font = UIFont(26)
    cache = TextCache()
    prompt = '아무 키나 눌러 계속' if font_source()[1] else 'Press any key to continue'
    start = perf_counter()
    frame = 0
    sdl2.SDL_ShowCursor(sdl2.SDL_DISABLE)
    while True:
        draw_background(title)
        cache.draw(font,prompt,397,224,(251,235,205),True,.85+.15*sin((perf_counter()-start)*3))
        if hook:
            hook('title',frame)
        p.update_canvas()
        advance = False
        for event in poll():
            if event.type == sdl2.SDL_QUIT:
                return False
            if event.type == sdl2.SDL_KEYDOWN:
                if event.key.keysym.sym == sdl2.SDLK_q:
                    return False
                if not event.key.repeat:
                    advance = True
        if advance:
            break
        frame += 1
        p.delay(.012)
    loading = p.load_image(str(ROOT/'hero_departure_concept.png'))
    draw_background(loading)
    if hook:
        hook('loading',0)
    p.update_canvas()
    return True
