"""착지 지점에 고정되는 양옆 근접 강타. 투사체가 아니다."""
from attack import Attack
from dataclasses import replace
from world import Rect
import giant_skill_settings as cfg


class LandingAttack(Attack):
    def __init__(self,owner,fall_distance=0):
        self.fall_distance=max(0,fall_distance)
        self.fall_bonus=min(cfg.S_FALL_BONUS_CAP,self.fall_distance/100*cfg.S_FALL_BONUS_PER_100)
        damage=int(cfg.S_HIT.damage*(1+self.fall_bonus)+.5)
        from growth_settings import TEMPER_RESONANCE
        extra = TEMPER_RESONANCE[owner.temper_level] * min(1, .4+self.fall_distance/400)
        super().__init__(owner,replace(cfg.S_HIT,damage=damage,reach=cfg.S_HIT.reach*(1+extra)))
        self.center=owner.x+owner.width/2
        self.ground=owner.y
        self.scale=owner.body_scale

    @property
    def bounds(self):
        return Rect(self.center-self.data.reach*self.scale,self.ground,
                    self.center+self.data.reach*self.scale,
                    self.ground+self.data.height*self.scale)
