"""축적은 몸 바깥 혼불, 검무는 실제 판정 전체 예고와 가느다란 검흔."""
from math import sin,cos,pi


def draw(actor,camera):
    from pico2d import pico2d as p
    import sdl2
    sdl2.SDL_SetRenderDrawBlendMode(p.renderer,sdl2.SDL_BLENDMODE_BLEND)
    spirit=actor.spirit
    if spirit.mode=='CHARGE':
        # 중심을 비워 탈과 공격 가능한 몸을 가리지 않는다.
        for i in range(28):
            t=(spirit.age*.65+i/28)%1
            side=-1 if i%2 else 1
            x=actor.x+actor.width/2+side*(25+35*(1-t))
            y=actor.y+12+t*actor.height*1.25
            sx,sy=camera.screen_point(x+sin(t*9+i)*5,y)
            r=(1+2*t)*camera.zoom
            p.draw_rectangle(sx-r,sy-r,sx+r,sy+r,85,195,255,a=int(100+140*t),filled=True)
        return
    a=actor.attack
    for cut in getattr(a,'cuts',(a,)):
        draw_cut(cut,camera)
    draw_hits(a,camera)


def draw_cut(a,camera):
    from pico2d import pico2d as p
    import sdl2
    b=a.warning
    if a.phase=='STARTUP':
        progress=a.elapsed/a.data.startup
        # 실제 사선 판정과 같은 평행사변형. 바깥 사각형까지 위험하다고 표시하지 않는다.
        import ctypes
        vertices=(sdl2.SDL_Vertex*4)()
        for i,(x,y) in enumerate(a.polygon):
            sx,sy=camera.screen_point(x,y)
            vertices[i].position=sdl2.SDL_FPoint(sx,p.get_canvas_height()-1-sy)
            vertices[i].color=sdl2.SDL_Color(210,30,50,int(40+40*progress))
        indices=(ctypes.c_int*6)(0,1,2,0,2,3)
        sdl2.SDL_RenderGeometry(p.renderer,None,vertices,4,indices,6)
        for i,(x,y) in enumerate(a.polygon):
            ex,ey=a.polygon[(i+1)%4]
            for j in range(35):
                t=j/34;sx,sy=camera.screen_point(x+(ex-x)*t,y+(ey-y)*t)
                p.draw_rectangle(sx-1,sy-1,sx+1,sy+1,255,90,105,filled=True)
        return
    fade=1 if a.phase=='ACTIVE' else max(0,1-(a.elapsed-a.data.startup-a.data.active)/.22)
    if fade:
        age=max(0,a.elapsed-a.data.startup)
        bottom_x=(a.polygon[0][0]+a.polygon[1][0])/2
        top_x=(a.polygon[2][0]+a.polygon[3][0])/2
        half=cfg_half(a)
        # 삼중 검날: 청보라 가장자리·물결치는 청염·가느다란 흰 중심. 면을 채우지 않는다.
        for i in range(96):
            t=i/95
            x=bottom_x+(top_x-bottom_x)*t;y=b.bottom+(b.top-b.bottom)*t
            envelope=sin(t*pi)**.5
            for layer in (-1,0,1):
                offset=layer*half*.55*envelope+sin(t*27-age*19+layer)*half*.10*envelope
                sx,sy=camera.screen_point(x+offset,y)
                radius=(2+3*envelope)*camera.zoom
                color=(215,250,255) if layer==0 else ((95,125,245) if layer<0 else (45,205,255))
                p.draw_rectangle(sx-radius,sy-camera.zoom*2,sx+radius,sy+camera.zoom*2,
                                 *color,a=int((245 if layer==0 else 145)*fade),filled=True)
        # 검날 뒤로 분리되는 혼 조각. 고정 인덱스로 렌더링 중 난수를 소비하지 않는다.
        for i in range(24):
            t=(i+.5)/24;side=-1 if i%2 else 1
            x=bottom_x+(top_x-bottom_x)*t+side*half*(.35+age*1.2)
            y=b.bottom+(b.top-b.bottom)*t+sin(i*7)*age*45
            sx,sy=camera.screen_point(x,y);r=(1+(i%3))*camera.zoom
            p.draw_rectangle(sx-r,sy-r*.5,sx+r,sy+r*.5,95,215,255,a=int(190*fade),filled=True)
        # 지면 접촉에는 짧은 부채꼴 불꽃. 캐릭터 높이까지 불투명하게 솟지 않는다.
        for i in range(18):
            side=-1 if i%2 else 1;t=(i//2+1)/9
            x=bottom_x+side*(8+t*half)*(1+age*2)
            y=b.bottom+sin(t*pi)*18*max(0,1-age*3)
            sx,sy=camera.screen_point(x,y);r=camera.zoom*(1+2*(1-t))
            p.draw_rectangle(sx-r,sy-r,sx+r,sy+r,125,225,255,a=int(210*fade),filled=True)
def draw_hits(a,camera):
    from pico2d import pico2d as p
    for x,y,age in a.hit_effects:
        # 실제 명중에만 교차 섬광. 대상 중심을 덮는 폭발 대신 얇은 네 갈래 검흔.
        for arm in range(4):
            angle=pi/4+arm*pi/2
            for step in range(6):
                radius=4+step*2+age*40
                sx,sy=camera.screen_point(x+cos(angle)*radius,y+sin(angle)*radius)
                p.draw_rectangle(sx-1.5,sy-1,sx+1.5,sy+1,225,250,255,
                                 a=int(220*max(0,1-age/.16)),filled=True)
        for i in range(8):
            r=5+age*65;angle=i*pi/4
            sx,sy=camera.screen_point(x+cos(angle)*r,y+sin(angle)*r)
            p.draw_rectangle(sx-1,sy-1,sx+1,sy+1,220,245,255,a=int(255*(1-age/.22)),filled=True)


def cfg_half(attack):
    return (attack.polygon[1][0]-attack.polygon[0][0])/2
