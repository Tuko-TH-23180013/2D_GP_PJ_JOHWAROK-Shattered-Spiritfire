"""거대 스킬 전용 데모 모션. 평타 프레임을 재사용하지 않는다."""
from pathlib import Path
import math
import sdl2
from pico2d import pico2d as p2d
ROOT=Path(__file__).resolve().parent/'Sprite_sheet'/'Hero_giant_skill_demo_v1'
# PNG 좌상단 기준 사각형과 발 중심. 생성 시트의 비균등 여백을 명시한다.
FRAMES=((0,0,430,400,180,380),(435,0,430,400,210,380),
        (870,0,480,400,190,380),(1350,0,424,400,180,380),
        (0,400,440,487,190,450),(440,400,430,487,210,310),
        (870,400,475,487,180,450),(1345,400,429,487,190,450))


def draw(sprites,p,camera):
    k=p.skills
    if not k.kind or not k.kind.startswith('giant_'):return False
    a=p.attack
    if k.kind=='giant_thrust':
        index=0 if k.age<.11 else 1 if a.phase=='STARTUP' else 2 if a.phase=='ACTIVE' else 3
    else:
        index=(4 if k.kind=='giant_slam_prepare' or k.kind=='giant_slam_fall' and p.vy>0
               else 5 if k.kind=='giant_slam_fall' else 6 if a.phase=='ACTIVE' else 7)
    image=sprites.giant_skill_hero
    x,y,w,h,px,py=FRAMES[index]
    scale=82/350*p.body_scale
    if p.facing<0:px=w-px
    image.clip_composite_draw(x,image.h-y-h,w,h,0,'h' if p.facing<0 else '',
        *camera.screen_point(p.x+p.width/2+(w/2-px)*scale,p.y+(py-h/2)*scale),
        w*scale*camera.zoom,h*scale*camera.zoom)
    if k.kind=='giant_slam_fall' and p.vy<=0:
        image.opacify(.35)
        sdl2.SDL_SetTextureColorMod(image.texture,180,100,255)
        try:
            image.clip_draw(598,image.h-855,133,155,
                           *camera.screen_point(p.x+p.width/2,p.y+25*p.body_scale),
                           66*p.body_scale*camera.zoom,110*p.body_scale*camera.zoom)
        finally:
            image.opacify(1);sdl2.SDL_SetTextureColorMod(image.texture,255,255,255)
    if a and a.phase=='ACTIVE':
        b=a.bounds
        cx,cy=(b.left+b.right)/2,(b.bottom+b.top)/2
        # 혼 방망이만 별도 확대: 본체 복제가 아니며 투사체도 아니다.
        image.opacify(.48)
        sdl2.SDL_SetTextureColorMod(image.texture,190,115,255)
        try:
            if k.kind=='giant_thrust':
                image.clip_composite_draw(700,image.h-285,155,120,0,'h' if p.facing<0 else '',
                    *camera.screen_point(cx,cy),(b.right-b.left)*camera.zoom,
                    (b.top-b.bottom)*camera.zoom*.8)
            else:
                image.clip_draw(598,image.h-855,133,155,
                    *camera.screen_point(cx+p.facing*42*p.body_scale,b.bottom+45*p.body_scale),
                    90*p.body_scale*camera.zoom,90*p.body_scale*camera.zoom)
                # 착지점에서 지면 가까이 펼쳐지는 균열. 판정 밖 투사체 없음.
                for side in (-1,1):
                    last=(cx,b.bottom+4)
                    for j in range(1,9):
                        end=(cx+side*(b.right-b.left)*.5*j/8,
                             b.bottom+(3+(j%3)*3)*p.body_scale)
                        p2d.draw_line(*camera.screen_point(*last),*camera.screen_point(*end),255,207,105)
                        last=end
                for i in range(14):
                    t=(i*.17+k.age*2)%1
                    sx=b.left+(b.right-b.left)*(i+.5)/14
                    sy=b.bottom+(7+t*18)*p.body_scale
                    width=(8+5*math.sin(i))*p.body_scale
                    p2d.draw_rectangle(*camera.screen_rect(sx-width,sy-3,sx+width,sy+5),
                                       140,80,180,a=int(100*(1-t)),filled=True)
        finally:
            image.opacify(1);sdl2.SDL_SetTextureColorMod(image.texture,255,255,255)
        for i in range(18):
            t=(i*.137+k.age*3)%1
            sx=cx+math.cos(i*2.4)*(b.right-b.left)*.46*t
            sy=cy+math.sin(i*2.4)*(b.top-b.bottom)*.45*t
            p2d.draw_rectangle(*camera.screen_rect(sx-1,sy-1,sx+2,sy+2),
                               255,211,122,a=int(220*(1-t)),filled=True)
    return True
