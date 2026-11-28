"""잠금/개방을 구분하는 임시 픽셀 포탈. 상호작용은 MapGame이 담당."""
from math import sin,cos,pi
from pathlib import Path
import json

ASSET_ROOT=Path(__file__).resolve().parent/'Sprite_sheet'/'Portal'/'stone_altar_demo_v1'
ATLAS=json.loads((ASSET_ROOT/'atlas.json').read_text(encoding='utf-8'))
OPEN_DURATION=.85  # Demo reveal time; does not delay the existing F condition.

def reward_positions(bounds,ability=False):
    return ((bounds.left-180,bounds.bottom),)+(((bounds.left-90,bounds.bottom),) if ability else ())

def draw_asset(image,sheet,index,camera,x,bottom,width=None,height=None):
    sx,sy,w,h=ATLAS[sheet]['frames'][index]
    if width is None:width=height*w/h
    if height is None:height=width*h/w
    image.clip_draw(sx,ATLAS[sheet]['size'][1]-sy-h,w,h,
        *camera.screen_point(x,bottom+height/2),width*camera.zoom,height*camera.zoom)

def draw_altar(image,bounds,camera,ability=False,opened=False):
    from pico2d import pico2d as p2d
    # Foundation's walking top coincides with the existing floor, not a new step.
    draw_asset(image,'props',0,camera,bounds.left-50,bounds.bottom-18,width=380,height=22)
    draw_asset(image,'props',2,camera,bounds.left-215,bounds.bottom,height=85)
    for x,y in reward_positions(bounds,ability):
        draw_asset(image,'props',1,camera,x+6,y,width=64,height=14)
    color=(75,205,215) if opened else (107,88,69)
    for x in range(int(bounds.left-166),int(bounds.left+42),12):
        p2d.draw_rectangle(*camera.screen_rect(x,bounds.bottom+1,x+6,bounds.bottom+3),*color,filled=True)

def draw_reward_chest(image,chest,camera):
    base=2 if chest.kind=='ability' else 0
    # Identical scale for closed/open states prevents the base shrinking when the lid opens.
    reference_width=ATLAS['chests']['frames'][base][2]
    frame=base+int(chest.claimed)
    w,h=ATLAS['chests']['frames'][frame][2:]
    scale=(40 if chest.kind=='ability' else 52)/reference_width
    draw_asset(image,'chests',frame,camera,chest.x+6,chest.y+14,width=w*scale,height=h*scale)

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
        def frame(index,alpha):
            image.opacify(alpha)
            draw_asset(image,'portal_atlas',index,camera,cx,bounds.bottom,height=180)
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
