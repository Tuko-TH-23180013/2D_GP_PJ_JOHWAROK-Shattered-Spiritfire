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
            effect(sprites,camera,1,cx,p.y+40*s,75*s,150*s,.7)
    elif k.kind=='giant_slam_hit':
        b=a.bounds;t=k.age
        fade=max(0,1-t/.48)
        size=(b.right-b.left)*min(1,.65+t*5)
        effect(sprites,camera,2,(b.left+b.right)/2,b.bottom+32*s,size,76*s,fade)
        if t<.12:
            effect(sprites,camera,3,cx+p.facing*35*s,b.bottom+18*s,70*s,70*s,1-t/.12)


def hits(sprites,p,camera):
    for x,y,age,kind in p.skills.feedback.hits:
        fade=max(0,1-age/.32)
        size=(65 if kind=='giant_thrust' else 85)*(1+.6*age/.32)
        effect(sprites,camera,3,x,y,size,size,fade)
        for i in range(12):
            angle=i*2.399
            distance=10+age*(85+i*6)
            sx=x+math.cos(angle)*distance
            sy=y+math.sin(angle)*distance-age*age*150
            r=1+2*fade
            p2d.draw_rectangle(*camera.screen_rect(sx-r,sy-r,sx+r,sy+r),
                               *( (255,223,145) if i%2 else (190,119,244)),
                               a=int(230*fade),filled=True)
