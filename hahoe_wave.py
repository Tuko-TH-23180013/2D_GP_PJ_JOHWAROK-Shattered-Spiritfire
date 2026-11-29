"""반월 회전 후 좌우로 분리되는 검기. 같은 시전의 피해는 한 번만 적용."""
from attack import Attack,AttackData
from world import Rect
import hahoe_settings as cfg


class SwordWave(Attack):
    kind='hahoe_wave'
    width=cfg.SWEEP_WAVE_WIDTH

    def __init__(self,parent,facing):
        super().__init__(parent.owner,AttackData('반월 검기',0,
            cfg.SWEEP_WAVE_DISTANCE/cfg.SWEEP_WAVE_SPEED,0,parent.data.damage,0,self.width,parent.data.height))
        self.parent=parent;self.facing=facing
        self.height=parent.data.height
        self.excluded_targets=parent.hit_targets
        self.x=parent.center_x+facing*parent.data.reach-(self.width if facing>0 else 0)
        self.previous_x=self.x
        self.y=parent.warning.bottom
        self.end_x=parent.warning.right-self.width if facing>0 else parent.warning.left

    @property
    def bounds(self):
        return Rect(min(self.x,self.previous_x),self.y,max(self.x,self.previous_x)+self.width,self.y+self.height)

    def on_hit_target(self,target):
        self.parent.hit_targets.add(target)
        self.parent._shown_hits.add(target)
        self.parent.hit_effects.append((target.x+target.width/2,target.y+target.height*.55,0))

    def update(self,dt,world):
        if self.owner.hp<=0 or self.owner.state in ('DOWN','WAKE') or self.hit_targets:
            self.elapsed=self.data.active
            return
        self.previous_x=self.x
        delta=self.facing*cfg.SWEEP_WAVE_SPEED*dt
        distance=min(delta,self.end_x-self.x) if self.facing>0 else max(delta,self.end_x-self.x)
        world.move_x(self,distance)
        self.advance(dt)
        if abs(self.x-self.end_x)<1e-8 or abs(self.x-self.previous_x-distance)>1e-7:
            self.elapsed=self.data.active


def draw(shot,camera):
    from hahoe_fx import wave
    wave(shot,camera)
