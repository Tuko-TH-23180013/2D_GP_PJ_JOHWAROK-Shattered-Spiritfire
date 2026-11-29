"""읽기 전용 시계형 쿨타임. 12시부터 시계 방향으로 드러나는 아이콘."""
import math
from functools import lru_cache
from pico2d import pico2d as p2d


def fraction(remaining,total):
    return max(0.,min(1.,remaining/total)) if total>0 else 0.


@lru_cache(maxsize=256)
def sector(radius,step):
    """아이콘 사각형 전체의 시계형 음영을 스캔라인으로 캐시한다."""
    start=math.tau*(1-step/120)
    spans=[]
    for y in range(-radius,radius):
        run=None
        for x in range(-radius,radius+1):
            inside=(x<radius and
                    math.atan2(x,y)%math.tau>=start)
            if inside and run is None:run=x
            if not inside and run is not None:
                spans.append((run,y,x,y+1));run=None
    return tuple(spans)


def draw(hud,x,y,size,remaining,total,usable=False):
    if remaining<=0 or total<=0:return
    ratio=fraction(remaining,total)
    radius=round(size/2)
    step=max(1,math.ceil(ratio*120))
    for l,b,r,t in sector(radius,step):
        p2d.draw_rectangle(x+l,y+b,x+r-1,y+t-1,7,10,22,
                           a=55 if usable else 95,filled=True)
    # 0.0초가 표시된 채 아직 사용할 수 없는 혼동을 방지한다.
    seconds=math.ceil(remaining*10)/10
    p2d.draw_rectangle(x-19,y-6,x+19,y+7,7,10,22,a=110,filled=True)
    hud.text(x,y,f'{seconds:.1f}초',f'{seconds:.1f}s',centered=True,font=hud.small)
