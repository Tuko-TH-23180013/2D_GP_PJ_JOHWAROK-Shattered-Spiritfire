"""하회탈 무사 데모 80프레임. 렌더링은 전투 시간·충돌을 변경하지 않는다."""
import json
from pathlib import Path
from math import sin,cos,pi
from hahoe_settings import DISPLAY_HEIGHT, MASK_FALL_SECONDS, BODY_RELEASE_SECONDS, SPIRIT_FADE_SECONDS

ROOT=Path(__file__).resolve().parent/'Sprite_sheet/Monster/mid/hahoe_detail_demo_v1'
RIM_ROOT=ROOT.parent/'hahoe_outline'
RIM_FRAMES=json.loads((RIM_ROOT/'atlas.json').read_text(encoding='utf-8'))
ATLAS=json.loads((ROOT/'atlas.json').read_text(encoding='utf-8'))
ATLAS.update(json.loads((ROOT.parent/'hahoe_spirit_v1/atlas.json').read_text(encoding='utf-8')))
ATLAS.update(json.loads((ROOT.parent/'hahoe_death_v2/atlas.json').read_text(encoding='utf-8')))


def segment(progress, start, count):
    return start+min(count-1,max(0,int(progress*count)))


def pose(actor):
    if actor.hp<=0:
        age=actor.death_age
        if age<MASK_FALL_SECONDS:
            return 'collapse',segment(age/MASK_FALL_SECONDS,0,8)
        age-=MASK_FALL_SECONDS
        if age<BODY_RELEASE_SECONDS:
            return 'release',segment(age/BODY_RELEASE_SECONDS,0,8)
        return 'death',segment((age-BODY_RELEASE_SECONDS)/SPIRIT_FADE_SECONDS,11,5)
    if actor.state=='DOWN':
        return 'reactions',segment((actor.stagger_duration-actor.stagger_remaining)/.35,0,4)
    if actor.state=='WAKE':
        return 'reactions',segment(1-actor.wake_remaining/.7,4,4)
    spirit=getattr(actor,'spirit',None)
    if spirit and spirit.mode=='CHARGE':
        return 'spirit', min(5,int(spirit.age*8)) if spirit.age<.75 else 5+int(spirit.age*6)%3
    if spirit and spirit.mode=='BURST':
        a=actor.attack;start=8*(spirit.index%3+1)
        if a.phase=='STARTUP':return 'spirit',segment(a.elapsed/a.data.startup,start,3)
        if a.phase=='ACTIVE':return 'spirit',segment((a.elapsed-a.data.startup)/a.data.active,start+3,2)
        return 'spirit',segment((a.elapsed-a.data.startup-a.data.active)/a.data.recovery,start+5,3)
    a=actor.attack
    if a is not None:
        if actor.pattern in ('DRAW','SWEEP'):
            name=actor.pattern.lower()
            if a.phase=='STARTUP':return name,segment(a.elapsed/a.data.startup,0,6)
            if a.phase=='ACTIVE':return name,segment((a.elapsed-a.data.startup)/a.data.active,6,4)
            return name,segment((a.elapsed-a.data.startup-a.data.active)/a.data.recovery,10,6)
        name='downslash' if actor.combo_index==1 else 'slash'
        if a.phase=='STARTUP':
            return name,segment(a.elapsed/a.data.startup,0,6)
        if a.phase=='ACTIVE':
            return name,segment((a.elapsed-a.data.startup)/a.data.active,6,2)
        return name,segment((a.elapsed-a.data.startup-a.data.active)/a.data.recovery,8,4)
    if actor.state=='APPROACH':
        return 'motion',4+int(actor.motion_age*12)%8
    return 'motion',int(actor.motion_age*5)%4


def draw(visuals,actor,camera):
    from pico2d import pico2d as p2d
    import sdl2
    name,index=pose(actor)
    key='hahoe_detail_'+name
    if key not in visuals.monster_images:
        visuals.monster_images[key]=p2d.load_image(str(ROOT/ATLAS[name].get('path',name+'.png')))
        sdl2.SDL_SetTextureScaleMode(visuals.monster_images[key].texture,sdl2.SDL_ScaleModeNearest)
    image=visuals.monster_images[key]
    sheet=ATLAS[name];f=sheet['frames'][index]
    l,t,w,h=f['cell'];scale=DISPLAY_HEIGHT/sheet['body_height']
    direction=actor.attack.facing if actor.attack else actor.facing
    pivot=w*.46 if direction>0 else w*.54
    x=actor.x+actor.width/2+(w/2-pivot)*scale
    y=actor.y+(f['foot']-h/2)*scale
    if actor.hp>0 and name in RIM_FRAMES:
        rim=visuals.hahoe_rim
        left,top,rw,rh=RIM_FRAMES[name][index]
        rim.opacify(.30 if actor.invulnerable else .52)
        rim.clip_composite_draw(left,rim.h-top-rh,rw,rh,0,'h' if direction<0 else '',
                                *camera.screen_point(x,y),rw*camera.zoom,rh*camera.zoom)
    image.opacify(1)
    if actor.invulnerable:image.opacify(.65)
    sdl2.SDL_SetTextureColorMod(image.texture,*((255,170,170) if actor.hit_flash>0 else (255,255,255)))
    try:
        image.clip_composite_draw(l,image.h-t-h,w,h,0,'h' if direction<0 else '',
                                  *camera.screen_point(x,y),w*scale*camera.zoom,h*scale*camera.zoom)
    finally:
        image.opacify(1);sdl2.SDL_SetTextureColorMod(image.texture,255,255,255)


def draw_cut(actor,camera):
    from hahoe_fx import attack
    attack(actor,camera)
