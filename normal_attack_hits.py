"""평타 접촉점의 작은 불씨. 스킬보다 작고 짧게, 타격 정지 없이 표시."""
import math
from pico2d import pico2d as p2d


def draw(player,camera):
    for x,y,age,weapon,facing in player.skills.feedback.normal_hits:
        heavy=weapon=='giant'
        duration=.12 if heavy else .10
        fade=max(0,1-age/duration)
        radius=(8 if heavy else 6)*fade
        color=(255,212,143) if heavy else (178,236,245)
        for dx,dy in ((1,.35),(-.35,1)):
            p2d.draw_line(*camera.screen_point(x-dx*radius,y-dy*radius),
                          *camera.screen_point(x+dx*radius,y+dy*radius),
                          *(int(c*fade) for c in color))
        for i in range(4):
            angle=i*math.tau/4+.4
            distance=4+age*42
            sx=x+math.cos(angle)*distance;sy=y+math.sin(angle)*distance
            p2d.draw_rectangle(*camera.screen_rect(sx-1,sy-1,sx+1,sy+1),
                               *color,a=int(190*fade),filled=True)
