"""혼기 축적 전용8프레임. 상태/난수를 변경하지 않는 뒤 레이어 연출."""
from pathlib import Path
from math import sin,pi
import weakref
import hahoe_settings as cfg

ROOT=Path(__file__).resolve().parent/'Sprite_sheet/Monster/mid/hahoe_charge_v1'
_image=lambda:None


def bind(image):
    global _image
    _image=weakref.ref(image)


def draw(actor,camera):
    image=_image();spirit=actor.spirit
    if image is None or actor.hp<=0 or spirit.mode!='CHARGE':return
    progress=max(0,min(1,1-spirit.remaining/cfg.SPIRIT_CHARGE))
    # 후반에 흐름과 맥동을 조금 빠르게. 시간은 기존 축적 상태를 그대로 참조한다.
    frame=int(spirit.age*8+progress*progress*8)%8
    l,r=round(frame%4*image.w/4),round((frame%4+1)*image.w/4)
    t,b=round(frame//4*image.h/2),round((frame//4+1)*image.h/2)
    width=actor.width*(2.5+.3*progress)
    height=cfg.DISPLAY_HEIGHT*(1.3+.12*progress)
    pulse=(.5+.5*sin(spirit.age*pi*(3+progress*3)))*progress
    opacity=min(1,spirit.age/.3)*(.45+.25*progress+.12*pulse)
    image.opacify(opacity)
    try:
        image.clip_composite_draw(l,image.h-b,r-l,b-t,0,'',
                                  *camera.screen_point(actor.x+actor.width/2,actor.y+height/2-8),
                                  width*camera.zoom,height*camera.zoom)
    finally:image.opacify(1)
