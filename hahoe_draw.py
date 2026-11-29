"""귀면 발도: 고정 예고, 지형으로 제한한 돌진, 이동 구간을 빠짐없이 검사."""
from attack import Attack
from world import Rect
import hahoe_settings as cfg


def destination(owner,world,distance):
    x,_=world.sweep_position(owner,owner.facing*distance,0)
    # 같은 높이의 이어진 지면까지만 이동한다. 낭떠러지를 건너뛰지 않는다.
    spans=sorted((s.left,s.right) for s in world.solids if abs(s.top-owner.y)<1e-6)
    merged=[]
    for left,right in spans:
        if merged and left<=merged[-1][1]:
            merged[-1]=(merged[-1][0],max(right,merged[-1][1]))
        else:merged.append((left,right))
    support=next(((l,r) for l,r in merged if l<=owner.x and owner.x+owner.width<=r),None)
    if support is None:return owner.x
    return max(support[0],min(x,support[1]-owner.width))


class DrawAttack(Attack):
    def __init__(self,owner,world):
        super().__init__(owner,cfg.DRAW_HIT)
        self.start_x=self.previous_x=owner.x
        self.end_x=destination(owner,world,cfg.DRAW_DISTANCE)
        self.ground_y=owner.y
        self.hit_effects=[]
        self._shown_hits=set()
        self.warning=self._box(self.start_x,self.end_x)
        # 검의 추가 사거리도 벽을 넘겨 표시하지 않는다.
        l,r=self.warning.left,self.warning.right
        for s in world.solids:
            if s.one_way or s.top<=self.warning.bottom or s.bottom>=self.warning.top:continue
            if self.facing>0 and s.left>=owner.x+owner.width:l,r=l,min(r,s.left)
            elif self.facing<0 and s.right<=owner.x:l,r=max(l,s.right),r
        self.warning=Rect(l,self.warning.bottom,r,self.warning.top)

    def _box(self,x1,x2):
        edge=self.owner.width if self.facing>0 else 0
        low,high=sorted((x1+edge,x2+edge))
        if self.facing>0:high+=self.data.reach
        else:low-=self.data.reach
        bottom=self.ground_y+(self.owner.height-self.data.height)/2
        return Rect(low,bottom,high,bottom+self.data.height)

    @property
    def bounds(self):
        b=self._box(self.previous_x,self.owner.x)
        return Rect(max(b.left,self.warning.left),b.bottom,min(b.right,self.warning.right),b.top)

    def update(self,dt,world):
        self.hit_effects=[(x,y,age+dt) for x,y,age in self.hit_effects if age+dt<.22]
        for target in self.hit_targets-self._shown_hits:
            self.hit_effects.append((target.x+target.width/2,target.y+target.height*.55,0))
        self._shown_hits.update(self.hit_targets)
        self.previous_x=self.owner.x
        progress=max(0,min(1,(self.elapsed+dt-self.data.startup)/self.data.active))
        x=self.start_x+(self.end_x-self.start_x)*progress
        world.move_x(self.owner,x-self.owner.x)
        self.advance(dt)
