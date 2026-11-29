"""반월 검무: 전체 붉은 예고와 앞뒤로 감기는 낮은 혼 검기."""
from math import sin,cos,pi


def draw(actor,camera):
    a=actor.attack
    if actor.hp<=0 or a is None:return
    from pico2d import pico2d as p2d
    import sdl2
    sdl2.SDL_SetRenderDrawBlendMode(p2d.renderer,sdl2.SDL_BLENDMODE_BLEND)
    b=a.warning
    if a.phase=='STARTUP':
        progress=min(1,a.elapsed/a.data.startup)
        rect=camera.screen_rect(b.left,b.bottom,b.right,b.top)
        p2d.draw_rectangle(*rect,200,22,42,a=round(35+40*progress),filled=True)
        p2d.draw_rectangle(*rect,255,65,80,a=round(140+110*progress))
        from attack_telegraph import attack_telegraph,warning_pixels
        for x,y in warning_pixels(attack_telegraph(actor),16):
            sx,sy=camera.screen_point(x,y)
            p2d.draw_rectangle(sx-1,sy-1,sx+1,sy+1,255,100,110,filled=True)
        return
    from hahoe_fx import attack
    attack(actor,camera)
