"""잠금/개방을 구분하는 임시 픽셀 포탈. 상호작용은 MapGame이 담당."""
from math import sin,cos,pi
from pathlib import Path

ASSET_ROOT=Path(__file__).resolve().parent/'Sprite_sheet'/'Portal'/'village_demo_v1'
OPEN_DURATION=.85  # Demo reveal time; does not delay the existing F condition.

class PortalVisual:
    def __init__(self):
        self.clock=0.0
        self.progress=0.0

    def update(self,dt,opened):
        self.clock+=dt
        self.progress=min(1.0,self.progress+dt/OPEN_DURATION) if opened else 0.0

    def draw(self,image,bounds,camera):
        from pico2d import pico2d as p2d
        cx=(bounds.left+bounds.right)/2
        # Each source cell has its own foot anchor; keep the physical frame in place.
        cell=image.w//2
        scale=180/790
        def frame(index,alpha):
            anchor=(450 if index==0 else 418)
            x=cx+(cell/2-anchor)*scale
            y=bounds.bottom+(840-image.h/2)*scale
            image.opacify(alpha)
            image.clip_draw(index*cell,0,cell,image.h,*camera.screen_point(x,y),
                            cell*scale*camera.zoom,image.h*scale*camera.zoom)
        try:
            frame(0,1)
            if self.progress:
                frame(1,self.progress)
        finally:
            image.opacify(1)
        if not self.progress: return
        # The slit collapses into the activated interior as the art cross-fades.
        t=self.progress
        if t<1:
            for i in range(16):
                y=bounds.bottom+22+i*8
                x=cx+sin(i*1.7+self.clock*9)*3*(1-t)
                p2d.draw_rectangle(*camera.screen_rect(x-1,y,x+1,y+6),
                                    140,245,255,filled=True)
        for i in range(12):
            a=i*pi/6+self.clock*.8
            x=cx+cos(a)*(60+4*sin(self.clock*2+i))
            y=bounds.bottom+87+sin(a)*78
            pulse=.65+.35*sin(self.clock*4+i)
            color=(int(70*pulse),int(225*pulse),int(250*pulse))
            p2d.draw_rectangle(*camera.screen_rect(x-1,y-1,x+1,y+2),*color,filled=True)
        if t<1:
            for i in range(32):
                a=i*pi/16
                x=cx+cos(a)*(25+55*t)
                y=bounds.bottom+3+sin(a)*7
                p2d.draw_rectangle(*camera.screen_rect(x-2,y,x+2,y+1),
                                    70,int(230*(1-t)),int(250*(1-t)),filled=True)


def draw_portal(bounds,camera,opened,elapsed):
    from pico2d import pico2d as p2d
    cx,cy = (bounds.left+bounds.right)/2,(bounds.bottom+bounds.top)/2
    color = (100,240,220) if opened else (115,85,140)
    for i in range(32):
        angle = i*2*pi/32
        x,y = cx+38*cos(angle),cy+68*sin(angle)
        p2d.draw_rectangle(*camera.screen_rect(x-3,y-3,x+3,y+3),*color,filled=True)
    for i in range(7):
        y = bounds.bottom+15+(elapsed*40+i*18)%120
        x = cx+sin(elapsed*2+i)*20 if opened else cx
        p2d.draw_rectangle(*camera.screen_rect(x-2,y-2,x+2,y+2),*color,filled=True)
    if not opened:
        p2d.draw_rectangle(*camera.screen_rect(cx-10,cy-8,cx+10,cy+8),175,90,110,filled=True)
