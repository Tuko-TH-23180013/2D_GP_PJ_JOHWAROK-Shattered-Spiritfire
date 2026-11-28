"""잠금/개방을 구분하는 임시 픽셀 포탈. 상호작용은 MapGame이 담당."""
from math import sin,cos,pi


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
