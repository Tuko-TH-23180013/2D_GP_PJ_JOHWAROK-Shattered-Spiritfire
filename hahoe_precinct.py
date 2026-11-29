"""중간보스 전실의 물리적인 전용 문. 상호작용은 MapGame에서 처리한다."""
from pathlib import Path

ROOT=Path(__file__).resolve().parent/'Sprite_sheet/Environment/hahoe_precinct_v1'
OPEN_SECONDS=1.3

# 원본의 투명 여백을 제외한 영역 (좌측, 상단, 너비, 높이).
LINK_RECTS = {
    'vista': (4, 20, 625, 556),
    'arch': (637, 72, 631, 486),
    'lamp': (135, 586, 322, 592),
    'cargo': (549, 731, 691, 446),
}


def draw_link_prop(image, name, camera, x, ground, width, opacity=1):
    left, top, w, h = LINK_RECTS[name]
    height = width*h/w
    if x+width/2 < camera.x or x-width/2 > camera.x+camera.visible_width:
        return
    image.opacify(opacity)
    try:
        image.clip_draw(left,image.h-top-h,w,h,*camera.screen_point(x,ground+height/2),
                        width*camera.zoom,height*camera.zoom)
    finally:
        image.opacify(1)


def draw_granary_arrival(image, room, camera):
    x, ground = room.start_position
    draw_link_prop(image,'arch',camera,x+12,ground,174)
    draw_link_prop(image,'lamp',camera,x+132,ground,46)
    draw_link_prop(image,'cargo',camera,x+238,ground,86)


def draw_granary_departure(image, gate, camera, progress):
    x = (gate.left+gate.right)/2
    draw_link_prop(image,'lamp',camera,x-128,gate.bottom,46)
    if progress>0:
        draw_link_prop(image,'vista',camera,x,gate.bottom+28,72,progress*.92)


class GateOpening:
    def __init__(self):self.age=0.;self.opening=False
    def update(self,dt):
        if self.opening:self.age=min(OPEN_SECONDS,self.age+dt)
        return self.opening and self.age>=OPEN_SECONDS


def draw_gate(image,gate,state,camera):
    progress=state.age/OPEN_SECONDS if state.opening else 0
    draw_threshold(image,gate,camera,0,progress,360)


def draw_threshold(image,gate,camera,row,progress,width):
    column=min(3,int(max(0,progress)*4))
    left=round(column*image.w/4)+6
    right=round((column+1)*image.w/4)-6
    top=round(row*image.h/2)+8
    bottom=round((row+1)*image.h/2)-(23 if row==0 else 46)
    height=width*(bottom-top)/(right-left)
    center=camera.screen_point((gate.left+gate.right)/2,gate.bottom+height/2)
    image.clip_draw(left,image.h-bottom,right-left,bottom-top,*center,
                    width*camera.zoom,height*camera.zoom)
