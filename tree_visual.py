"""Front-facing sacred guardian, living branch ledges and attack footprints."""
from math import sin,pi
from pathlib import Path
from pico2d import pico2d as p
from sdl2 import SDL_SetTextureColorMod
SHEET=Path(__file__).resolve().parent/'Sprite_sheet/Monster/main/sacred_tree_twilight.png'


def draw(image,arm,claw,b,camera):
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
    if b.hp<=0:
        height*=1-.55*min(1,b.death_age/.8)
    sx,sy=camera.screen_point(c,b.y+height*.47)
    SDL_SetTextureColorMod(image.texture,255,160 if b.hit_flash>0 else 255,150 if b.hit_flash>0 else 255)
    flip='h' if a and a.move!='STEP' and a.facing>0 and phase==1 else ''
    image.clip_composite_draw(pose*512,(2-phase)*512,512,512,0,flip,sx,sy,
                              684*camera.zoom,height*camera.zoom)
    if a and a.move=='STEP':
        if a.phase=='STARTUP':
            frame=int(a.elapsed>=a.data.startup*.55)
        else:
            frame=2 if a.phase=='ACTIVE' else 3
        cw,ch=claw.w//2,claw.h//2
        _,dy=a.wrist_offset()
        width,height=345,134
        tip=a.wrist_x()+a.facing*a.claw_tip
        palm_x=tip-a.facing*width*.45
        palm_y=b.y+height*.48+60+dy
        claw.clip_composite_draw(frame%2*cw,(1-frame//2)*ch,cw,ch,0,
                                 'h' if a.facing>0 else '',*camera.screen_point(palm_x,palm_y),
                                 width*camera.zoom,height*camera.zoom)
    SDL_SetTextureColorMod(arm.texture,159,155,179)
    for i,ledge in enumerate(b.limbs):
        width=(ledge.right-ledge.left)*1.34
        height=width*.34
        center=(ledge.left+ledge.right)/2
        arm.composite_draw(0,'h' if i>=2 else '',*camera.screen_point(center,ledge.top-height*.12),
                           width*camera.zoom,height*camera.zoom)
    if a and a.move=='STEP' and a.phase=='ACTIVE':
        zone,=a.zones
        p.draw_rectangle(*camera.screen_rect(zone.left,zone.bottom,zone.right,zone.top),
                         235,69,71,a=75,filled=True)
        p.draw_line(*camera.screen_point(zone.left,zone.bottom+1),
                    *camera.screen_point(zone.right,zone.bottom+1),255,129,95)
        tip=a.wrist_x()+a.facing*a.claw_tip
        progress=max(0.,min(1.,(a.elapsed-a.data.startup)/a.data.active))
        length=min(69.,174*progress)*(1-.45*progress)
        for finger in range(3):
            x=tip-a.facing*finger*7
            y=a.floor+3+finger*5
            def point(u):
                return camera.screen_point(x-a.facing*length*u,y+12*u*u)
            for j in range(7):
                t=j/7
                end=(j+1)/7
                p.draw_line(*point(t),*point(end),*( (233,186,132) if j<2 else (158,103,103) ))
            p.draw_line(*camera.screen_point(x,y),*camera.screen_point(x+a.facing*4,y+4),245,205,153)
    elif a and a.phase in ('STARTUP','ACTIVE'):
        active=a.phase=='ACTIVE'
        for z in (a.zones if active else a.warning_zones):
            p.draw_rectangle(*camera.screen_rect(z.left,z.bottom,z.right,z.top),197,45,61,
                             a=75 if active else 36,filled=True)
            p.draw_rectangle(*camera.screen_rect(z.left,z.bottom,z.right,z.bottom+4),244,96,78,filled=True)
    if b.hp<=0:
        t=min(1,b.death_age/1.55)
        x,y=camera.screen_point(c+140*t,b.y+200-105*t+15*sin(t*pi))
        size=max(1,round(10*(1-t)*camera.zoom))
        p.draw_rectangle(x-size,y-size,x+size,y+size,67,211,246,filled=True)
        p.draw_rectangle(x-size/2,y-size/2,x+size/2,y+size/2,206,253,255,filled=True)

