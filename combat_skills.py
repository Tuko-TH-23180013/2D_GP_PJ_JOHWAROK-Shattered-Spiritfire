"""방망이 전투 스킬. 공격 객체는 기존 CombatSystem으로 판정한다."""
from attack import Attack, AttackData
import combat_skill_settings as cfg


class CombatSkills:
    def __init__(self):
        self.kind = None
        self.age = 0.0
        self.hit_index = 0
        self.a_cooldown = 0.0
        self.giant_a_cooldown = 0.0
        self.giant_s_cooldown = 0.0
        self.s_charges = cfg.S_MAX_CHARGES
        self.s_recharge = 0.0
        self.charge = 0.0
        self.power = 0.0
        self.direction = 1
        self.trail = []
        from giant_feedback import GiantFeedback
        self.feedback=GiantFeedback()

    @property
    def busy(self):
        return self.kind is not None

    def available(self, p):
        return (p.hp > 0 and p.weapon in ('basic','giant') and not self.busy
                and p.attack is None and p.dash_remaining <= 1e-9
                and p.switch_remaining <= 1e-9)

    def start_a(self, p):
        if p.weapon=='giant':
            import giant_skill_settings as giant
            if not self.available(p) or self.giant_a_cooldown>1e-9:return False
            self.kind,self.age,self.direction='giant_thrust',0.,p.facing
            self.giant_a_cooldown=giant.A_COOLDOWN
            from dataclasses import replace
            from growth_settings import TEMPER_RESONANCE
            hit = replace(giant.A_HIT, reach=giant.A_HIT.reach*(1+TEMPER_RESONANCE[p.temper_level]))
            if "giant" in p.techniques:
                hit = replace(hit,startup=hit.startup*.8)
            p.attack=Attack(p,hit,not p.grounded)
            p.attack_queued=False
            return True
        if not self.available(p) or self.a_cooldown > 1e-9:
            return False
        self.kind, self.age, self.hit_index = 'flurry', 0.0, 0
        self.a_cooldown = cfg.A_COOLDOWN
        self.next_hit(p)
        return True

    def next_hit(self, p):
        data = cfg.A_HITS[self.hit_index]
        if self.hit_index == len(cfg.A_HITS)-1 and "basic" in p.techniques:
            from dataclasses import replace
            data = replace(data,damage=data.damage*1.25)
        p.attack = Attack(p, data, not p.grounded,
                          self.hit_index % 3)
        p.attack.resonance = self.hit_index == len(cfg.A_HITS)-1
        p.attack_queued = False

    @property
    def charge_ratio(self):
        if self.charge >= cfg.S_CHARGE_TIME-1e-9:
            return 1.0
        return max(0, min(1, (self.charge-cfg.S_TAP_WINDOW) /
                          (cfg.S_CHARGE_TIME-cfg.S_TAP_WINDOW)))

    @property
    def rushing(self):
        return self.kind == 'rush' and self.age < cfg.S_DURATION-1e-9

    def start_s(self, p):
        if p.weapon=='giant':
            import giant_skill_settings as giant
            if not self.available(p) or self.giant_s_cooldown>1e-9:return False
            self.kind,self.age,self.direction='giant_slam_prepare',0.,p.facing
            self.giant_s_cooldown=giant.S_COOLDOWN
            self.slam_from_ground=p.grounded
            self.slam_peak_y=p.y
            p.drop_platforms.clear()
            return True
        if not self.available(p) or self.s_charges == 0:
            return False
        if self.s_charges == cfg.S_MAX_CHARGES:
            self.s_recharge = cfg.S_RECHARGE
        self.s_charges -= 1
        self.kind, self.age, self.charge, self.power = 'charge', 0.0, 0.0, 0.0
        return True

    def release_s(self, p):
        if self.kind != 'charge':
            return False
        self.power = self.charge_ratio
        self.kind, self.age, self.direction = 'rush', 0.0, p.facing
        self.trail = [(p.x,p.y,p.facing,p.body_scale,0.0,self.power)]
        def lerp(pair):
            return pair[0]+(pair[1]-pair[0])*self.power
        data = AttackData('혼불 폭쇄',0,cfg.S_DURATION,cfg.S_RECOVERY,
                          round(lerp(cfg.S_DAMAGE)),4,lerp(cfg.S_REACH),
                          lerp(cfg.S_HEIGHT),cfg.S_HITSTUN,
                          cfg.S_FULL_CHARGE_STUN if self.power >= 1 else 0)
        p.attack = Attack(p,data,not p.grounded)
        p.attack.resonance = self.power >= 1
        p.attack_queued = False
        return True

    def cancel(self, p, keep_trail=False):
        self.feedback.clear()
        if self.busy:
            p.attack = None
            p.attack_queued = False
        self.kind = None
        if not keep_trail:
            self.trail.clear()

    def update(self, p, dt):
        self.giant_a_cooldown=max(0,self.giant_a_cooldown-dt)
        self.giant_s_cooldown=max(0,self.giant_s_cooldown-dt)
        self.trail = [(x,y,f,s,age+dt,power) for x,y,f,s,age,power in self.trail if age+dt < .18]
        if self.rushing and (not self.trail or
                             self.trail[-1][4] >= .018 and abs(p.x-self.trail[-1][0]) > 2):
            self.trail.append((p.x,p.y,p.facing,p.body_scale,0.0,self.power))
        self.a_cooldown = max(0, self.a_cooldown - dt)
        if self.s_charges < cfg.S_MAX_CHARGES:
            self.s_recharge -= dt
            while self.s_recharge <= 1e-9 and self.s_charges < cfg.S_MAX_CHARGES:
                self.s_charges += 1
                self.s_recharge = self.s_recharge+cfg.S_RECHARGE if self.s_charges < cfg.S_MAX_CHARGES else 0
        if not self.busy:
            return
        self.age += dt
        if self.kind in ('giant_slam_prepare','giant_slam_fall'):
            self.slam_peak_y=max(self.slam_peak_y,p.y)
        if self.kind=='giant_slam_prepare':
            import giant_skill_settings as giant
            if self.age>=giant.S_PREPARE:
                self.kind,self.age='giant_slam_fall',0.
                p.vy=giant.S_JUMP if self.slam_from_ground and p.grounded else -giant.S_FALL_SPEED
                p.grounded=False
            return
        if self.kind=='giant_slam_fall':
            import giant_skill_settings as giant
            if p.grounded:
                from giant_slam import LandingAttack
                p.attack=LandingAttack(p,max(0,self.slam_peak_y-p.y))
                self.kind,self.age='giant_slam_hit',0.
            elif self.age>=giant.S_MAX_AIR_TIME:
                self.cancel(p)  # 바닥 없는 구간에서 시전 상태 고착 방지. 피해 없음.
            return
        if self.kind == 'charge':
            self.charge = min(cfg.S_CHARGE_TIME,self.charge+dt)
            return
        p.attack.advance(dt)
        if p.attack.phase == 'DONE':
            if self.kind in ('giant_thrust','giant_slam_hit'):
                self.cancel(p)
                return
            if self.kind == 'rush':
                self.cancel(p, keep_trail=True)
                return
            self.hit_index += 1
            if self.hit_index == len(cfg.A_HITS):
                self.cancel(p)
            else:
                self.next_hit(p)
