"""착지 지점에 고정되는 양옆 근접 강타. 투사체가 아니다."""
from attack import Attack
from world import Rect
import giant_skill_settings as cfg


class LandingAttack(Attack):
    def __init__(self,owner):
        super().__init__(owner,cfg.S_HIT)
        self.center=owner.x+owner.width/2
        self.ground=owner.y
        self.scale=owner.body_scale

    @property
    def bounds(self):
        return Rect(self.center-self.data.reach*self.scale,self.ground,
                    self.center+self.data.reach*self.scale,
                    self.ground+self.data.height*self.scale)
