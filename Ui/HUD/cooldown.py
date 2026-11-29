"""읽기 전용 시계형 쿨타임. 12시부터 시계 방향으로 드러나는 아이콘."""
import math
from functools import lru_cache
from pico2d import pico2d as p2d


def fraction(remaining,total):
    return max(0.,min(1.,remaining/total)) if total>0 else 0.


@lru_cache(maxsize=256)
def sector(radius,step):
    """남은 부채꼴을 가로 스캔라인으로 캐시해 매 프레임 삼각함수를 피한다."""
    start=math.tau*(1-step/120)
    spans=[]
    for y in range(-radius,radius):
        run=None
        for x in range(-radius,radius+1):
            inside=(x*x+y*y<=radius*radius and x<radius and
                    math.atan2(x,y)%math.tau>=start)
            if inside and run is None:run=x
            if not inside and run is not None:
                spans.append((run,y,x,y+1));run=None
    return tuple(spans)


def draw(hud,x,y,size,remaining,total,usable=False):
    if remaining<=0 or total<=0:return
    ratio=fraction(remaining,total)
    radius=round(size/2)-1
    step=max(1,math.ceil(ratio*120))
    for l,b,r,t in sector(radius,step):
        p2d.draw_rectangle(x+l,y+b,x+r-1,y+t-1,7,10,22,
                           a=100 if usable else 185,filled=True)
    start=math.tau*(1-ratio)
    color=(100,225,237) if usable else (218,185,133)
    for i in range(64):
        a=start+(math.tau-start)*i/64
        b=start+(math.tau-start)*(i+1)/64
        p2d.draw_line(x+math.sin(a)*radius,y+math.cos(a)*radius,
                      x+math.sin(b)*radius,y+math.cos(b)*radius,*color)
    p2d.draw_line(x,y,x+math.sin(start)*radius,y+math.cos(start)*radius,*color)
    # 0.0초가 표시된 채 아직 사용할 수 없는 혼동을 방지한다.
    seconds=math.ceil(remaining*10)/10
    p2d.draw_rectangle(x-19,y-6,x+19,y+7,7,10,22,a=215,filled=True)
    hud.text(x,y,f'{seconds:.1f}초',f'{seconds:.1f}s',centered=True,font=hud.small)
