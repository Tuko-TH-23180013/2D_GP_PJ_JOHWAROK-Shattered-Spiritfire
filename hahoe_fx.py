"""손으로 그린 질감의 검광 atlas. 전투 상태를 읽기만 하며 시작 시 로드한다."""
from pathlib import Path
import json
import weakref

ROOT=Path(__file__).resolve().parent/'Sprite_sheet/Monster/mid/hahoe_fx_v2'
ATLAS=json.loads((ROOT/'atlas.json').read_text(encoding='utf-8'))
_image=lambda:None


def bind(image):
    global _image
    _image=weakref.ref(image)


def sprite(row,progress,camera,x,y,width,height,angle=0,facing=1,opacity=1):
    image=_image()
    if image is None:return
    frame=min(5,max(0,int(progress*6)))
    l,top,w,h=ATLAS[row][frame]
    image.opacify(max(0,min(1,opacity)))
    try:
        image.clip_composite_draw(l,image.h-top-h,w,h,angle,'h' if facing<0 else '',
                                  *camera.screen_point(x,y),width*camera.zoom,height*camera.zoom)
    finally:image.opacify(1)


def hits(effects,camera,size=48):
    for x,y,age in effects:
        sprite(5,age/.22,camera,x,y,size,size,opacity=max(0,1-age/.22)*.85)


def attack(actor,camera):
    a=actor.attack
    if actor.hp<=0 or a is None or a.phase not in ('ACTIVE','RECOVERY'):return
    age=max(0,a.elapsed-a.data.startup)
    duration=a.data.active+.18
    progress=age/duration
    opacity=min(1,max(0,(duration-age)/.18))
    b=a.bounds
    if actor.pattern=='COMBO':
        sprite(0,progress,camera,(b.left+b.right)/2,(b.bottom+b.top)/2,
               b.right-b.left,b.top-b.bottom,
               facing=a.facing,opacity=opacity*.85)
        if a.phase=='ACTIVE':
            hits([(t.x+(t.width if a.facing<0 else 0),t.y+t.height*.55,age*.8)
                  for t in a.hit_targets],camera,30)
    elif actor.pattern=='DRAW':
        tip=actor.x+(actor.width if a.facing>0 else 0)+a.facing*a.data.reach
        origin=a.start_x+actor.width/2
        left=max(a.warning.left,min(origin,tip));right=min(a.warning.right,max(origin,tip))
        sprite(1,progress,camera,(left+right)/2,(b.bottom+b.top)/2,max(1,right-left),
               a.data.height,facing=a.facing,opacity=opacity)
        hits(a.hit_effects,camera)
    elif actor.pattern=='SWEEP':
        b=a.melee_bounds
        sprite(2,progress,camera,(b.left+b.right)/2,(b.bottom+b.top)/2,
               b.right-b.left,b.top-b.bottom,facing=a.facing,opacity=opacity)
        hits(a.hit_effects,camera,54)


def wave(shot,camera):
    sprite(3,(shot.elapsed*8%4)/6+.15,camera,shot.x+shot.width/2,
           shot.y+shot.height/2,shot.width,shot.height,facing=shot.facing,opacity=.95)


def rift(cut,camera):
    if cut.phase not in ('ACTIVE','RECOVERY'):return
    age=max(0,cut.elapsed-cut.data.startup);duration=cut.data.active+.20
    image=_image()
    if image is None:return
    import ctypes,sdl2
    from pico2d import pico2d as p
    frame=min(5,max(0,int(age/duration*6)))
    l,t,w,h=ATLAS[4][frame]
    uv=((l/image.w,(t+h)/image.h),((l+w)/image.w,(t+h)/image.h),
        ((l+w)/image.w,t/image.h),(l/image.w,t/image.h))
    alpha=int(255*min(.85,max(0,(duration-age)/.20)))
    vertices=(sdl2.SDL_Vertex*4)()
    for i,(x,y) in enumerate(cut.polygon):
        sx,sy=camera.screen_point(x,y)
        vertices[i].position=sdl2.SDL_FPoint(sx,p.get_canvas_height()-1-sy)
        vertices[i].tex_coord=sdl2.SDL_FPoint(*uv[i])
        vertices[i].color=sdl2.SDL_Color(255,255,255,alpha)
    indices=(ctypes.c_int*6)(0,1,2,0,2,3)
    sdl2.SDL_RenderGeometry(p.renderer,image.texture,vertices,4,indices,6)
