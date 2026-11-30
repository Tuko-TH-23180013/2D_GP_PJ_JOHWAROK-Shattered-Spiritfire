"""Front-facing sacred guardian, living branch ledges and attack footprints."""
from math import sin,pi
from pathlib import Path
from pico2d import pico2d as p
from sdl2 import SDL_SetTextureColorMod
SHEET=Path(__file__).resolve().parent/'Sprite_sheet/Monster/main/sacred_tree_twilight.png'


def draw(image,arm,b,camera):
    a=b.attack
    phase=b.phase_number
    pose=0
    if b.scene=='entrance':
        pose=1 if .65<b.scene_time<1.8 else 0
    elif b.scene=='fusion':
        phase=1 if b.scene_time<1.3 else 2
        pose=2 if b.scene_time>1.3 else 1
    elif a:
        pose=0 if a.move=='STEP' and a.phase=='STARTUP' else (1 if a.phase=='STARTUP' else 2)
    elif b.binding or b.state=='DOWN':
        pose=1 if b.binding else 2
    c=b.x+b.width/2
    height=416+2*sin(b.age*2)
    if b.hp<=0:
        height*=1-.55*min(1,b.death_age/.8)
    sx,sy=camera.screen_point(c,b.y+height*.47)
    SDL_SetTextureColorMod(image.texture,255,160 if b.hit_flash>0 else 255,150 if b.hit_flash>0 else 255)
    flip='h' if a and a.facing>0 and phase==1 else ''
    image.clip_composite_draw(pose*512,(2-phase)*512,512,512,0,flip,sx,sy,
                              684*camera.zoom,height*camera.zoom)
    SDL_SetTextureColorMod(arm.texture,159,155,179)
    for i,ledge in enumerate(b.limbs):
        width=(ledge.right-ledge.left)*1.34
        height=width*.34
        center=(ledge.left+ledge.right)/2
        arm.composite_draw(0,'h' if i>=2 else '',*camera.screen_point(center,ledge.top-height*.12),
                           width*camera.zoom,height*camera.zoom)
    if a and a.phase in ('STARTUP','ACTIVE'):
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

