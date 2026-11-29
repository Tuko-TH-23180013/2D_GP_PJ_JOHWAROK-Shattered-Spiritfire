"""제자리 주변 베기. 예고와 실제 범위를 공유하고 벽 너머를 잘라낸다."""
from attack import Attack
from world import Rect
import hahoe_settings as cfg


class SweepAttack(Attack):
    def __init__(self,owner,world):
        super().__init__(owner,cfg.SWEEP_HIT)
        self.center_x=owner.x+owner.width/2
        bottom=owner.y+cfg.SWEEP_BOTTOM
        top=bottom+self.data.height
        left,right=self.center_x-self.data.reach,self.center_x+self.data.reach
        for s in world.solids:
            if s.one_way or s.top<=bottom or s.bottom>=top:continue
            if s.right<=self.center_x:left=max(left,s.right)
            elif s.left>=self.center_x:right=min(right,s.left)
        self.warning=Rect(left,bottom,right,top)
        self.melee_bounds=self.warning
        left,right=self.center_x-self.data.reach-cfg.SWEEP_WAVE_DISTANCE,self.center_x+self.data.reach+cfg.SWEEP_WAVE_DISTANCE
        for s in world.solids:
            if s.one_way or s.top<=bottom or s.bottom>=top:continue
            if s.right<=self.center_x:left=max(left,s.right)
            elif s.left>=self.center_x:right=min(right,s.left)
        self.warning=Rect(left,bottom,right,top)
        self.waves_emitted=False
        self.hit_effects=[]
        self._shown_hits=set()

    @property
    def bounds(self):
        return self.melee_bounds

    def update(self,dt,world):
        self.hit_effects=[(x,y,age+dt) for x,y,age in self.hit_effects if age+dt<.22]
        for target in self.hit_targets-self._shown_hits:
            self.hit_effects.append((target.x+target.width/2,target.y+target.height*.55,0))
        self._shown_hits.update(self.hit_targets)
        self.advance(dt)
        if not self.waves_emitted and self.elapsed>=self.data.startup+self.data.active:
            self.waves_emitted=True
            from hahoe_wave import SwordWave
            for facing in (-1,1):
                # 근접 범위 안에 벽이 있으면 그 벽 밖에서 검기를 생성하지 않는다.
                edge=self.center_x+facing*self.data.reach
                if self.warning.left<edge<self.warning.right:
                    self.owner.projectiles.append(SwordWave(self,facing))
