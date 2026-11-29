"""마을 수비대의 마지막 흔적. 비상호작용 배경 소품, 충돌·보상·난수 변경 없음."""
from pathlib import Path
import json
from dataclasses import dataclass
from functools import lru_cache

ROOT=Path(__file__).resolve().parent/'Sprite_sheet/Environment/guard_aftermath_v1'
ATLAS=json.loads((ROOT/'atlas.json').read_text(encoding='utf-8'))


@dataclass(frozen=True)
class Trace:
    kind:int
    x:float
    y:float
    width:float
    flip:bool=False


# 군모 → 무기/붕대 → 수비병 유해 → 문 앞 마지막 방어선.
LAYOUTS={
    'courtyard':((0,720,100,40),),
    'workshop':((1,410,190,85),(7,850,100,45)),
    'pottery':((3,1050,100,65),(4,1800,100,115),(0,1960,190,38)),
    'market':((6,900,550,120),(1,1500,100,85),(5,1600,280,80),(2,1780,460,70)),
    'sanctuary':((3,220,100,60),(0,280,100,35)),
    'hahoe_approach':((0,270,100,42),(1,370,100,95),(4,510,100,125),
                       (3,650,100,65),(6,760,100,120),(5,860,100,85),(2,925,100,70)),
    'hahoe_arena':((4,180,100,115),(1,280,100,80),(4,820,100,110),(2,1150,100,70)),
}


@lru_cache(maxsize=32)
def placements(room):
    result=[];world=room.create_world()
    for index,(kind,x,y,width) in enumerate(LAYOUTS.get(room.art_theme,())):
        supports=[s for s in world.solids if abs(s.top-y)<.01 and s.left<=x<=s.right and s.right-s.left>=width]
        if not supports:continue
        support=min(supports,key=lambda s:s.right-s.left)
        x=max(support.left+width/2,min(support.right-width/2,x))
        result.append(Trace(kind,x,y,width,index%2==1))
    return tuple(result)


def draw(image,room,camera,gust=0.):
    import sdl2
    from math import sin,cos
    sdl2.SDL_SetTextureColorMod(image.texture,190,195,205)
    try:
        for trace in placements(room):
            l,t,w,h=ATLAS['frames'][trace.kind];height=trace.width*h/w
            if trace.x+trace.width/2<camera.x or trace.x-trace.width/2>camera.x+camera.visible_width:continue
            angle=gust if trace.kind==2 else 0.
            image.clip_composite_draw(l,image.h-t-h,w,h,angle,'h' if trace.flip else '',
                *camera.screen_point(trace.x-sin(angle)*height/2,trace.y+cos(angle)*height/2),
                trace.width*camera.zoom,height*camera.zoom)
    finally:sdl2.SDL_SetTextureColorMod(image.texture,255,255,255)
