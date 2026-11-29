"""방망이 전투 스킬. 공격 객체는 기존 CombatSystem으로 판정한다."""
from attack import Attack
import combat_skill_settings as cfg


class CombatSkills:
    def __init__(self):
        self.kind = None
        self.age = 0.0
        self.hit_index = 0
        self.a_cooldown = 0.0

    @property
    def busy(self):
        return self.kind is not None

    def available(self, p):
        return (p.hp > 0 and p.weapon == 'basic' and not self.busy
                and p.attack is None and p.dash_remaining <= 1e-9
                and p.switch_remaining <= 1e-9)

    def start_a(self, p):
        if not self.available(p) or self.a_cooldown > 1e-9:
            return False
        self.kind, self.age, self.hit_index = 'flurry', 0.0, 0
        self.a_cooldown = cfg.A_COOLDOWN
        self.next_hit(p)
        return True

    def next_hit(self, p):
        p.attack = Attack(p, cfg.A_HITS[self.hit_index], not p.grounded,
                          self.hit_index % 3)
        p.attack_queued = False
        p.end_dash_invulnerability()

    def cancel(self, p):
        if self.busy:
            p.attack = None
            p.attack_queued = False
        self.kind = None

    def update(self, p, dt):
        self.a_cooldown = max(0, self.a_cooldown - dt)
        if not self.busy:
            return
        self.age += dt
        p.attack.advance(dt)
        if p.attack.phase == 'DONE':
            self.hit_index += 1
            if self.hit_index == len(cfg.A_HITS):
                self.cancel(p)
            else:
                self.next_hit(p)
