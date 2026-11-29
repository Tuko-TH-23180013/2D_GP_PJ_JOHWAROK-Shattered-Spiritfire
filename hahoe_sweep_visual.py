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
    elapsed=a.elapsed-a.data.startup
    fade=1 if a.phase=='ACTIVE' else max(0,1-(elapsed-a.data.active)/.20)
    if fade>0:
        head=a.facing*min(1,elapsed/a.data.active)*2*pi
        cy=(b.bottom+b.top)/2
        for i in range(240):
            t=i/239;angle=head-a.facing*(1-t)*pi*1.65
            for inset in (0,4):
                x=a.center_x+cos(angle)*(a.data.reach-inset)
                y=cy+sin(angle)*(a.data.height/2-3-inset*.3)
                if not (b.left<=x<=b.right):continue
                sx,sy=camera.screen_point(x,y)
                r=(1.2+1.8*t)*camera.zoom
                color=(205,245,255) if inset==0 else (60,150,225)
                p2d.draw_rectangle(sx-r,sy-r*.65,sx+r,sy+r*.65,*color,
                                   a=int(fade*(70+180*t)),filled=True)
    # 실제 맞은 곳에만 짧은 교차 섬광과 흩어지는 혼 조각.
    for x,y,age in a.hit_effects:
        alpha=int(255*max(0,1-age/.22))
        for n in range(4):
            angle=pi/4+n*pi/2
            for radius in (4,7,10):
                sx,sy=camera.screen_point(x+cos(angle)*(radius+age*35),y+sin(angle)*(radius+age*35))
                p2d.draw_rectangle(sx-1,sy-1,sx+1,sy+1,210,250,255,a=alpha,filled=True)
