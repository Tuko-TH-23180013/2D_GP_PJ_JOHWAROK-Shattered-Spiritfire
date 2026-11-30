"""플레이어 실제 명중 연출 기록. 피해/경직/넉백 수치와 독립."""
import math
import giant_skill_settings as cfg


class GiantFeedback:
    def __init__(self):
        self.clear()

    def clear(self):
        self.hits=[]
        self.basic_hits=[]
        self.normal_hits=[]
        self.temper_hits=[]
        self.stop=0.
        self.shake_time=0.
        self.clock=0.
        self.attack=None

    def hit(self,attack,target,kind):
        level = getattr(attack.owner,'temper_level',0)
        if level and (getattr(attack,'resonance',False) or kind in ('giant_thrust','giant_slam_hit')):
            b = getattr(target,'hurt_bounds',target.bounds)
            x = b.left if attack.facing > 0 else b.right
            self.temper_hits.append((x,(b.bottom+b.top)/2,0.,attack.owner.weapon,level))
        if kind is None:
            from weapon_data import WEAPONS
            weapon=getattr(attack.owner,'weapon',None)
            data=WEAPONS.get(weapon)
            if data and attack.data in (*data.combo,data.air):
                b=target.hurt_bounds if hasattr(target,'hurt_bounds') else target.bounds
                a=attack.bounds
                x=max(a.left,min(a.right,b.left if attack.facing>0 else b.right))
                y=(max(a.bottom,b.bottom)+min(a.top,b.top))/2
                self.normal_hits.append((x,y,0.,weapon,attack.facing))
            return
        if kind not in ('flurry','rush','giant_thrust','giant_slam_hit'):return
        b=target.hurt_bounds if hasattr(target,'hurt_bounds') else target.bounds
        a=attack.bounds
        x=(max(a.left,b.left)+min(a.right,b.right))/2
        y=(max(a.bottom,b.bottom)+min(a.top,b.top))/2
        if kind in ('flurry','rush'):
            self.basic_hits.append((x,y,0.,kind,attack.facing))
            return  # 기본 폼은 작은 연출만: 추가 타격 정지/진동 없음.
        self.hits.append((x,y,0.,kind))
        if self.attack is not attack:
            self.attack=attack
            self.stop=cfg.HITSTOP_A if kind=='giant_thrust' else cfg.HITSTOP_S
            self.shake_time=cfg.HIT_SHAKE_TIME
            self.clock=0.

    def tick(self,dt):
        stopped=self.stop>0
        self.stop=max(0,self.stop-dt)
        self.shake_time=max(0,self.shake_time-dt)
        self.clock+=dt
        self.hits=[(x,y,age+dt,k) for x,y,age,k in self.hits if age+dt<.32]
        self.basic_hits=[(x,y,age+dt,k,f) for x,y,age,k,f in self.basic_hits
                         if age+dt<(.16 if k=='flurry' else .22)]
        self.normal_hits=[(x,y,age+dt,w,f) for x,y,age,w,f in self.normal_hits
                          if age+dt<(.10 if w=='basic' else .12)]
        self.temper_hits = [(x,y,age+dt,w,l) for x,y,age,w,l in self.temper_hits if age+dt < .2]
        return stopped

    @property
    def offset(self):
        power=cfg.HIT_SHAKE_PIXELS*self.shake_time/max(.001,cfg.HIT_SHAKE_TIME)
        return (math.sin(self.clock*110)*power,math.cos(self.clock*135)*power*.6)
