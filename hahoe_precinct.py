"""중간보스 전실의 물리적인 전용 문. 상호작용은 MapGame에서 처리한다."""
from pathlib import Path

ROOT=Path(__file__).resolve().parent/'Sprite_sheet/Environment/hahoe_precinct_v1'
OPEN_SECONDS=1.3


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
