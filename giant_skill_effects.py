"""전용 생성 데모 atlas와 명중 반응. 월드 판정은 생성하지 않는다."""
import math
import sdl2
from pico2d import pico2d as p2d
RECTS=((0,105,645,445),(680,0,510,625),(0,790,630,300),(685,670,520,485))


def effect(sprites,camera,index,x,y,w,h,alpha=1,facing=1):
    im=sprites.giant_skill_fx
    sx,sy,sw,sh=RECTS[index]
    im.opacify(max(0,min(1,alpha)))
    sdl2.SDL_SetTextureBlendMode(im.texture,sdl2.SDL_BLENDMODE_ADD)
    try:
        im.clip_composite_draw(sx,im.h-sy-sh,sw,sh,0,'h' if facing<0 else '',
                              *camera.screen_point(x,y),w*camera.zoom,h*camera.zoom)
    finally:
        im.opacify(1)
        sdl2.SDL_SetTextureBlendMode(im.texture,sdl2.SDL_BLENDMODE_BLEND)


def cast(sprites,p,camera):
    k=p.skills;s=p.body_scale;cx=p.x+p.width/2
    a=p.attack
    if k.kind=='giant_thrust':
        if a.phase=='STARTUP':
            q=min(1,k.age/a.data.startup)
            effect(sprites,camera,3,cx+p.facing*42*s,p.y+46*s,35*s*q,35*s*q,.45)
        elif a.phase in ('ACTIVE','RECOVERY'):
            t=max(0,k.age-a.data.startup)
            fade=max(0,1-t/(a.data.active+.15))
            b=a.bounds
            effect(sprites,camera,0,(b.left+b.right)/2,p.y+48*s,
                   b.right-b.left,90*s,.85*fade,p.facing)
    elif k.kind=='giant_slam_fall':
        if p.vy>0:
            effect(sprites,camera,0,cx-p.facing*26*s,p.y+12*s,85*s,40*s,.45,p.facing)
        else:
            effect(sprites,camera,1,cx,p.y+35*s,65*s,135*s,.48)
    elif k.kind=='giant_slam_hit':
        b=a.bounds;t=k.age
        fade=max(0,1-t/.48)
        size=(b.right-b.left)*min(1,.65+t*5)
        effect(sprites,camera,2,(b.left+b.right)/2,b.bottom+20*s,size,48*s,fade)
        ground_impact(sprites,camera,b,t,s)
        if t<.12:
            effect(sprites,camera,3,cx+p.facing*35*s,b.bottom+9*s,80*s,30*s,1-t/.12)


def ground_impact(sprites,camera,b,t,scale):
    """발 밑에서 양옆으로 뻗는 낮은 충격. 피해와 지형은 변경하지 않는다."""
    fade=max(0,1-t/.5)
    if not fade:return
    cx=(b.left+b.right)/2
    half=(b.right-b.left)/2
    spread=min(1,.22+t*7)
    for side in (-1,1):
        # 움직이는 낮은 먼지 전면과 지면에 남는 갈라짐.
        front=cx+side*half*spread
        effect(sprites,camera,2,front,b.bottom+11*scale,65*scale,26*scale,.8*fade,side)
        last=(cx,b.bottom+2*scale)
        for i in range(1,10):
            x=cx+side*half*spread*i/9
            y=b.bottom+(2+(i%3)*2)*scale
            # 굵은 금빛 가장자리와 밝은 중심, 짧은 가지 균열.
            for dy,color in ((-1,(137,77,34)),(0,(255,216,121)),(1,(255,242,187))):
                p2d.draw_line(*camera.screen_point(last[0],last[1]+dy*scale),
                              *camera.screen_point(x,y+dy*scale),
                              *(int(c*fade) for c in color))
            if i%2:
                p2d.draw_line(*camera.screen_point(x,y),
                    *camera.screen_point(x-side*7*scale,y+7*scale),
                    int(235*fade),int(179*fade),int(96*fade))
            last=(x,y)
        # 낮게 솟는 돌 파편: 얼굴 높이까지 올라오지 않는다.
        for i in range(7):
            travel=min(1,t/.3)
            x=cx+side*half*(.18+.11*i)*(.4+.6*travel)
            y=b.bottom+(4+math.sin(math.pi*travel)*(12+i%3*5))*scale
            r=(2+i%2)*scale
            p2d.draw_rectangle(*camera.screen_rect(x-r,y-r,x+r,y+r),
                               105,82,107,a=int(230*fade),filled=True)
            p2d.draw_line(*camera.screen_point(x-r,y+r),*camera.screen_point(x+r,y+r),
                          int(255*fade),int(199*fade),int(112*fade))


def hits(sprites,p,camera):
    for x,y,age,kind in p.skills.feedback.hits:
        fade=max(0,1-age/.32)
        size=(42 if kind=='giant_thrust' else 52)*(1+.6*age/.32)
        # 작은 중심 섬광은 빠르게 사라지고 외곽 파편만 남는다.
        effect(sprites,camera,3,x,y,size,size,.7*max(0,1-age/.16))
        for i in range(12):
            angle=i*2.399
            distance=18+age*(85+i*6)
            sx=x+math.cos(angle)*distance
            sy=y+math.sin(angle)*distance-age*age*150
            r=1+2*fade
            p2d.draw_rectangle(*camera.screen_rect(sx-r,sy-r,sx+r,sy+r),
                               *( (255,223,145) if i%2 else (190,119,244)),
                               a=int(230*fade),filled=True)
