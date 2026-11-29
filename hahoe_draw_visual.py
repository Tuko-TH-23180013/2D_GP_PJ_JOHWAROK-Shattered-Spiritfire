"""발도 위험 면/혼 검기/실제 명중 섬광. 모두 배우 뒤에 그린다."""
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
        # 위/아래 가장자리 작은 픽셀이 칼이 나갈 방향으로 흐른다.
        for i in range(max(1,int((b.right-b.left)/16))):
            x=b.left+(i*16+a.facing*progress*16)%(max(1,b.right-b.left))
            for y in (b.bottom,b.top):
                sx,sy=camera.screen_point(x,y)
                p2d.draw_rectangle(sx-1,sy-1,sx+1,sy+1,255,100,110,filled=True)
        return
    from hahoe_fx import attack
    attack(actor,camera)
