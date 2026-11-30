"""Front-facing sacred guardian, living branch ledges and attack footprints."""
from math import sin,pi
from pathlib import Path
from pico2d import pico2d as p
from sdl2 import SDL_SetTextureColorMod
SHEET=Path(__file__).resolve().parent/'Sprite_sheet/Monster/main/sacred_tree_twilight.png'


def draw_sled(image,a,camera):
    wind=min(1.,a.elapsed/a.data.startup)
    rest=max(0.,(a.elapsed-a.data.startup-a.data.active)/a.data.recovery)
    broken=a.phase=='RECOVERY'
    frame=3 if broken else 2 if a.phase=='ACTIVE' else int(wind>.55)
    cw,ch=image.w//2,image.h//2
    direction=-a.facing
    x,y=a.sled_x,a.floor
    height=a.sled_height*min(1.,.15+wind*1.7)
    width=a.sled_radius*2.55
    eye=x+direction*width*.18
    anchor=a.center+a.facing*(a.sled_inner-a.sled_radius)
    sag=12*(1-wind)
    previous=camera.screen_point(eye,y+height*.55)
    for i in range(1,17):
        t=i/16
        point=camera.screen_point(eye+(anchor-eye)*t,y+height*.55+18*t-sag*sin(pi*t))
        if not broken or (rest<.65 and abs(t-.42)>.12+rest*.4):
            p.draw_line(*previous,*point,191,154,102)
        previous=point
    image.opacify(max(0.,1-rest) if broken else 1.)
    try:
        image.clip_composite_draw(frame%2*cw,(1-frame//2)*ch,cw,ch,0,
                                  'h' if direction<0 else '',*camera.screen_point(x,y+height*.54),
                                  width*camera.zoom,height*1.3*camera.zoom)
    finally:
        image.opacify(1)


def draw(image,arm,sled,b,camera):
    a=b.attack
    phase=b.phase_number
    pose=0
    if b.scene=='entrance':
        pose=1 if .65<b.scene_time<1.8 else 0
    elif b.scene=='fusion':
        phase=1 if b.scene_time<1.3 else 2
        pose=2 if b.scene_time>1.3 else 1
    elif a:
        pose=0 if a.move=='STEP' else (1 if a.phase=='STARTUP' else 2)
    elif b.binding or b.state=='DOWN':
        pose=1 if b.binding else 2
    c=b.x+b.width/2
    height=416+2*sin(b.age*2)
    if b.state=='DOWN':
        height*=.73
    if b.hp<=0:
        height*=1-.55*min(1,b.death_age/.8)
    sx,sy=camera.screen_point(c,b.y+height*.47)
    SDL_SetTextureColorMod(image.texture,255,160 if b.hit_flash>0 else 255,150 if b.hit_flash>0 else 255)
    flip='h' if a and a.move!='STEP' and a.facing>0 and phase==1 else ''
    image.clip_composite_draw(pose*512,(2-phase)*512,512,512,0,flip,sx,sy,
                              684*camera.zoom,height*camera.zoom)
    SDL_SetTextureColorMod(arm.texture,159,155,179)
    for i,ledge in enumerate(b.limbs):
        width=(ledge.right-ledge.left)*1.34
        height=width*.34
        center=(ledge.left+ledge.right)/2
        arm.composite_draw(0,'h' if i>=2 else '',*camera.screen_point(center,ledge.top-height*.12),
                           width*camera.zoom,height*camera.zoom)
    if b.binding or b.binding_broken or (a and a.move=='GRASP'):
        from sacred_tree import BIND_SECONDS
        tension=1-b.binding/BIND_SECONDS
        broken=b.binding_broken>0
        for side in (-1,1):
            previous=None
            for i in range(25):
                t=i/24
                x=c+side*(38+215*t)
                y=b.y+205-106*t-(1-tension)*48*sin(pi*t)
                if broken:
                    y-=(1-b.binding_broken/.6)*46*sin(pi*t)
                point=camera.screen_point(x,y)
                if previous and not (broken and .36<t<.68):
                    p.draw_line(*previous,*point,234,int(184-72*tension),84)
                    p.draw_line(previous[0],previous[1]+2,point[0],point[1]+2,136,87,64)
                previous=point
    if a and a.move=='STEP' and a.phase=='ACTIVE':
        zone,=a.zones
        p.draw_rectangle(*camera.screen_rect(zone.left,zone.bottom,zone.right,zone.top),
                         235,69,71,a=75,filled=True)
        p.draw_line(*camera.screen_point(zone.left,zone.bottom+1),
                    *camera.screen_point(zone.right,zone.bottom+1),255,129,95)
    elif a and a.phase in ('STARTUP','ACTIVE'):
        active=a.phase=='ACTIVE'
        for z in (a.zones if active else a.warning_zones):
            p.draw_rectangle(*camera.screen_rect(z.left,z.bottom,z.right,z.top),197,45,61,
                             a=75 if active else 36,filled=True)
            p.draw_rectangle(*camera.screen_rect(z.left,z.bottom,z.right,z.bottom+4),244,96,78,filled=True)
    if a and a.move=='STEP':
        draw_sled(sled,a,camera)
    if b.hp<=0:
        t=min(1,b.death_age/1.55)
        x,y=camera.screen_point(c+140*t,b.y+200-105*t+15*sin(t*pi))
        size=max(1,round(10*(1-t)*camera.zoom))
        p.draw_rectangle(x-size,y-size,x+size,y+size,67,211,246,filled=True)
        p.draw_rectangle(x-size/2,y-size/2,x+size/2,y+size/2,206,253,255,filled=True)

