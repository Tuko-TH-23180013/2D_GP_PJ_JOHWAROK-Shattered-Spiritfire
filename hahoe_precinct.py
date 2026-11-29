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
    frame=min(7,int(state.age/OPEN_SECONDS*8)) if state.opening else 0
    l,r=round(frame%4*image.w/4),round((frame%4+1)*image.w/4)
    t,b=round(frame//4*image.h/2),round((frame//4+1)*image.h/2)
    image.clip_draw(l,image.h-b,r-l,b-t,*camera.screen_point((gate.left+gate.right)/2,gate.bottom+185),
                    400*camera.zoom,400*camera.zoom)
