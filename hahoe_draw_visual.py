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
    # 짧은 잔광: 평타보다 길고 선명하되 화면을 채우는 면 이펙트는 피한다.
    age=max(0,a.elapsed-a.data.startup-a.data.active)
    strength=1 if a.phase=='ACTIVE' else max(0,1-age/.22)
    if strength>0:
        tip=actor.x+(actor.width if a.facing>0 else 0)+a.facing*a.data.reach
        tip=max(b.left,min(b.right,tip))
        origin=max(b.left,min(b.right,a.start_x+actor.width/2))
        cy=(b.bottom+b.top)/2
        for i in range(100):
            t=i/99;x=origin+(tip-origin)*t
            for layer in (-1,0,1):
                y=cy+layer*(4+sin(t*pi)*9)
                sx,sy=camera.screen_point(x,y)
                radius=(1.2+1.4*t)*camera.zoom
                color=(210,248,255) if layer==0 else (55,150,215)
                p2d.draw_rectangle(sx-radius,sy-radius*.5,sx+radius,sy+radius*.5,
                                   *color,a=int(220*strength*(1 if layer==0 else .55)),filled=True)
    for x,y,age in a.hit_effects:
        fade=max(0,1-age/.22)
        for n in range(6):
            angle=n*pi/3+.2
            for r in (4,7,10):
                sx,sy=camera.screen_point(x+cos(angle)*(r+age*30),y+sin(angle)*(r+age*30))
                p2d.draw_rectangle(sx-1,sy-1,sx+1,sy+1,200,245,255,a=int(255*fade),filled=True)
