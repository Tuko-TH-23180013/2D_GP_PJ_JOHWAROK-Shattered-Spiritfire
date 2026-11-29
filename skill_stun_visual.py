"""강인도 다운과 다른 짧은 기절: 머리 위 세 개의 픽셀 별. 글자 없음."""
from math import sin
from pico2d import pico2d as p2d


def draw(actor,camera):
    if actor.hp<=0 or getattr(actor,'skill_stun_remaining',0)<=0:
        return
    age=actor.skill_stun_age
    cx=actor.x+actor.width/2
    cy=actor.y+actor.height+29
    for i in range(3):
        x=cx+(i-1)*12
        y=cy+(4 if i==1 else 0)+sin(age*16+i*2)*2
        # 어두운 가장자리, 금빛 십자, 밝은 중심으로 작은 별 형태.
        for radius,color in ((4,(37,27,58)),(3,(255,210,95)),(1,(255,255,220))):
            for dx,dy in ((radius,1),(1,radius)):
                p2d.draw_rectangle(*camera.screen_rect(x-dx,y-dy,x+dx,y+dy),*color,filled=True)
