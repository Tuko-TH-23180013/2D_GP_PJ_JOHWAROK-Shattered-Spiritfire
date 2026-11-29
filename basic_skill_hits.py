"""기본 폼 전투 스킬의 작은 명중 연출. 일반 평타는 제외."""
import math
from pico2d import pico2d as p2d


def draw(sprites,p,camera):
    for x,y,age,kind,facing in p.skills.feedback.basic_hits:
        rush=kind=='rush'
        duration=.22 if rush else .16
        fade=max(0,1-age/duration)
        # A 짧은 교차 섬광 / S 전방으로 뻗는 혼불 조각.
        length=(15 if rush else 10)*fade
        for dx,dy in (((1,.35),(-.3,1)) if not rush else ((facing,0),(facing*.6,.6))):
            p2d.draw_line(*camera.screen_point(x-dx*length,y-dy*length),
                          *camera.screen_point(x+dx*length,y+dy*length),
                          int(160*fade),int(245*fade),int(255*fade))
        p2d.draw_rectangle(*camera.screen_rect(x-2*fade,y-2*fade,x+2*fade,y+2*fade),
                           230,255,255,a=int(210*fade),filled=True)
        for i in range(6):
            angle=(i-2.5)*.32 if rush else i*math.tau/6+.4
            distance=8+age*(55+i*4)
            sx=x+math.cos(angle)*distance*(facing if rush else 1)
            sy=y+math.sin(angle)*distance
            r=1.5*fade
            p2d.draw_rectangle(*camera.screen_rect(sx-r,sy-r,sx+r,sy+r),
                               *((102,230,255) if i%2 else (184,150,250)),
                               a=int(210*fade),filled=True)
