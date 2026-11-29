"""하회탈 무사 데모 80프레임. 렌더링은 전투 시간·충돌을 변경하지 않는다."""
import json
from pathlib import Path
from math import sin,cos,pi
from monster_sprites import duration
from hahoe_settings import DISPLAY_HEIGHT

ROOT=Path(__file__).resolve().parent/'Sprite_sheet/Monster/mid/hahoe_detail_demo_v1'
ATLAS=json.loads((ROOT/'atlas.json').read_text(encoding='utf-8'))
ATLAS.update(json.loads((ROOT.parent/'hahoe_spirit_v1/atlas.json').read_text(encoding='utf-8')))


def segment(progress, start, count):
    return start+min(count-1,max(0,int(progress*count)))


def pose(actor):
    if actor.hp<=0:
        return 'reactions',segment(actor.death_age/duration('hahoe_death'),8,4)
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
    alpha=max(0,min(1,(1-actor.death_age/duration('hahoe_death'))/.25)) if actor.hp<=0 else 1
    image.opacify(alpha)
    if actor.invulnerable:image.opacify(.65)
    sdl2.SDL_SetTextureColorMod(image.texture,*((255,170,170) if actor.hit_flash>0 else (255,255,255)))
    try:
        image.clip_composite_draw(l,image.h-t-h,w,h,0,'h' if direction<0 else '',
                                  *camera.screen_point(x,y),w*scale*camera.zoom,h*scale*camera.zoom)
    finally:
        image.opacify(1);sdl2.SDL_SetTextureColorMod(image.texture,255,255,255)


def draw_cut(actor,camera):
    """짧고 선명한 칼날 궤적. 면을 채우지 않으며 캐릭터 뒤 레이어에 표시."""
    a=actor.attack
    if actor.hp<=0 or actor.pattern!='COMBO' or a is None or a.phase!='ACTIVE':return
    from pico2d import pico2d as p2d
    progress=(a.elapsed-a.data.startup)/a.data.active
    b=a.bounds
    cy=(b.bottom+b.top)/2
    edge=b.left if a.facing>0 else b.right
    for i in range(64):
        t=i/63
        # 칼끝으로 갈수록 밝고 굵어지는 짧은 궤적. 2타는 대각선.
        x=edge+a.facing*a.data.reach*t
        y=cy+(sin(t*pi)*12 if actor.combo_index==0 else (0.5-t)*a.data.height*.8)
        y+=(.5-progress)*7
        sx,sy=camera.screen_point(x,y)
        size=(1.1+1.5*t)*camera.zoom
        color=(160+int(90*t),195+int(55*t),225+int(25*t))
        p2d.draw_rectangle(sx-size,sy-size*.45,sx+size,sy+size*.45,*color,filled=True)
    # 실제 명중 지점에만 작고 날카로운 튐. 추가 피해/정지 없음.
    if a.hit_targets and progress<.6:
        for target in a.hit_targets:
            x=target.x+(target.width if a.facing<0 else 0)
            y=max(b.bottom,min(cy,target.y+target.height*.7))
            for n in range(4):
                angle=pi/4+n*pi/2
                for radius in (3,5,7):
                    sx,sy=camera.screen_point(x+cos(angle)*radius,y+sin(angle)*radius)
                    p2d.draw_rectangle(sx-1,sy-1,sx+1,sy+1,235,245,255,filled=True)
