"""데모 보스 전용 행동. Boss의 스태거/다운/기상 규칙을 공유한다."""
from attack import Attack, AttackData
from boss import Boss, SWING, RUSH
from monsters import DemoLife
import hahoe_settings as hahoe

SLASH = AttackData('Hahoe slash', .55, .15, .50, 18, 0, 130, 100)
THRUST = AttackData('Hahoe thrust', .40, .18, .40, 15, 0, 150, 70)


class DemoBoss(DemoLife, Boss):
    basic_delay = 0.0

    def apply_skill_stun(self, seconds):
        if self.attack and self.pattern in ('COMBO', 'SWING'):
            self.basic_delay = max(self.basic_delay, seconds)

    def begin_update(self, dt, player, world):
        if self.update_death(dt):
            return False
        if self.state in ('DOWN', 'WAKE') or player.hp <= 0:
            super().update(dt, player, world)
            return False
        if self.attack is None and self.basic_delay > 0:
            self.basic_delay = max(0, self.basic_delay - dt)
            return False
        return True

    def advance_pattern(self, dt, world, speed=0):
        if self.attack.phase == 'ACTIVE' and speed:
            old = self.x
            delta = self.attack.facing * speed * dt
            edge = self.x + (self.width + delta if delta > 0 else delta)
            supported = any(s.left <= edge <= s.right and abs(s.top - self.y) < 6 for s in world.solids)
            if supported:
                world.move_x(self, delta)
            if abs(self.x - old - delta) > 1e-6:
                self.attack.elapsed = self.attack.data.startup + self.attack.data.active
        self.attack.advance(dt)
        self.state = self.attack.phase
        if self.state == 'DONE':
            self.attack = None
            self.state = 'NORMAL'
            self.cooldown = .50


class Hahoe(DemoBoss):
    width, height = hahoe.BODY_WIDTH, hahoe.BODY_HEIGHT

    @property
    def death_done(self):
        return self.hp <= 0 and self.death_age >= hahoe.DEATH_SECONDS

    def __init__(self, x=1000, y=100):
        super().__init__(x, y)
        self.init_demo('hahoe')
        self.max_hp = self.hp = hahoe.MAX_HP
        self.combat_seconds = 0.0
        self.down_count = 0
        self.stagger_limit = hahoe.STAGGER_LIMIT
        self.stagger_resist_remaining = 0.0
        self.pattern = 'SLASH'
        self.combo_index = None
        self.motion_age = 0.0
        self.draw_cooldown = hahoe.DRAW_FIRST_DELAY  # 발도/반월이 공유하는 예약 타이머.
        self.next_skill = 'DRAW'
        from hahoe_spirit import SpiritCycle
        self.spirit = SpiritCycle()

    @property
    def can_accumulate_stagger(self):
        return super().can_accumulate_stagger and self.stagger_resist_remaining <= 1e-9

    def on_combat_hit(self):
        charging = self.spirit.mode == 'CHARGE'
        previous_state = self.state
        super().on_combat_hit()
        if self.state == "DOWN" and previous_state != "DOWN":
            self.down_count += 1
            self.stagger_limit += hahoe.STAGGER_DOWN_GAIN
        if self.state in ('DOWN', 'DEAD'):
            self.basic_delay = 0
        self.spirit.hit(self, charging)
        if self.state in ('DOWN', 'DEAD'):
            self.combo_index = None
            self.draw_cooldown = hahoe.DRAW_INTERVAL

    def begin_draw(self, world):
        from hahoe_draw import DrawAttack
        self.combo_index = None
        self.pattern = 'DRAW'
        self.attack = DrawAttack(self,world)
        self.state = 'STARTUP'
        self.next_skill = 'SWEEP'

    def begin_sweep(self, world):
        from hahoe_sweep import SweepAttack
        self.combo_index = None
        self.pattern = 'SWEEP'
        self.attack = SweepAttack(self,world)
        self.state = 'STARTUP'
        self.next_skill = 'DRAW'

    def begin_cut(self, index):
        self.combo_index = index
        self.pattern = 'COMBO'
        self.attack = Attack(self, hahoe.COMBO[index], combo_index=index)
        self.state = 'STARTUP'

    def update(self, dt, player, world):
        if self.hp > 0 and player.hp > 0:
            self.combat_seconds += dt
            intervals = int((self.combat_seconds+1e-9)/hahoe.STAGGER_GROWTH_SECONDS)
            self.stagger_limit = (hahoe.STAGGER_LIMIT + intervals*hahoe.STAGGER_TIME_GAIN
                                  + self.down_count*hahoe.STAGGER_DOWN_GAIN)
        waking = self.state == "WAKE"
        self.stagger_resist_remaining = max(0,self.stagger_resist_remaining-dt)
        self.motion_age += dt
        if not self.begin_update(dt, player, world):
            if waking and self.state=='NORMAL':
                self.stagger_resist_remaining = hahoe.STAGGER_RESIST_SECONDS
            if player.hp <= 0:
                self.combo_index = None
                self.spirit.stop(self)
            if self.hp <= 0:
                self.spirit.stop(self)
            return
        if self.spirit.update(self, dt, player, world):
            return
        if self.pattern not in ('DRAW','SWEEP') or self.attack is None:
            self.draw_cooldown = max(0,self.draw_cooldown-dt)
        if self.attack:
            if self.pattern in ('DRAW','SWEEP'):
                self.attack.update(dt,world)
                self.state=self.attack.phase
                if self.state=='DONE':
                    self.attack=None
                    self.state='NORMAL'
                    self.cooldown=hahoe.SWEEP_REST if self.pattern=='SWEEP' else hahoe.DRAW_REST
                    self.draw_cooldown=hahoe.DRAW_INTERVAL
                return
            # 2타는 실제 ACTIVE 구간에만 짧게 전진. 방향은 각 타격의 준비 시작 때 고정.
            a = self.attack
            if self.combo_index == 1:
                active_dt = max(0, min(a.elapsed+dt,a.data.startup+a.data.active)
                                - max(a.elapsed,a.data.startup))
                delta = a.facing * hahoe.SECOND_STEP_SPEED * active_dt
                edge = self.x + (self.width+delta if delta > 0 else delta)
                if any(s.left <= edge <= s.right and abs(s.top-self.y)<6 for s in world.solids):
                    world.move_x(self, delta)
            a.advance(dt)
            self.state = a.phase
            if a.phase == 'DONE':
                if self.combo_index == 0 and not self.basic_delay:
                    dx = player.x + player.width/2 - (self.x + self.width/2)
                    self.facing = 1 if dx >= 0 else -1
                    self.begin_cut(1)
                else:
                    self.attack = None
                    self.combo_index = None
                    self.state = 'NORMAL'
                    self.cooldown = hahoe.COMBO_REST
            return
        self.cooldown = max(0, self.cooldown - dt)
        if self.cooldown > 0:
            return
        if self.spirit.cooldown <= 0 and self.can_accumulate_stagger:
            self.spirit.begin(self)
            return
        dx = player.x + player.width / 2 - self.x - self.width / 2
        self.facing = 1 if dx >= 0 else -1
        skill_range=(hahoe.SWEEP_HIT.reach if self.next_skill=='SWEEP' else
                     hahoe.DRAW_DISTANCE+hahoe.DRAW_HIT.reach)
        if self.draw_cooldown<=0 and abs(dx)<=skill_range:
            if self.next_skill=='SWEEP':self.begin_sweep(world)
            else:self.begin_draw(world)
            return
        if abs(dx) > hahoe.ENGAGE_DISTANCE:
            self.state = 'APPROACH'
            world.move_x(self, self.facing * hahoe.APPROACH_SPEED * dt)
            return
        if self.y < player.y+player.height and self.y+self.height > player.y:
            self.begin_cut(0)
        else:
            self.state = 'NORMAL'


class Guardian(DemoBoss):
    def __init__(self, x=1100, y=100):
        super().__init__(x, y)
        self.init_demo('guardian')
        self.sheet = 'guardian_sweep'

    def update(self, dt, player, world):
        if not self.begin_update(dt, player, world):
            return
        if self.attack:
            self.advance_pattern(dt, world, 600 if self.pattern == 'RUSH' else 0)
            return
        self.cooldown = max(0, self.cooldown - dt)
        if self.cooldown > 0:
            return
        dx = player.x + player.width / 2 - self.x - self.width / 2
        self.facing = 1 if dx >= 0 else -1
        self.pattern = 'SWING' if self.pattern_index % 2 == 0 else 'RUSH'
        if self.pattern == 'SWING' and abs(dx) > 190:
            self.state = 'APPROACH'
            world.move_x(self, self.facing * 130 * dt)
            return
        self.sheet = 'guardian_sweep' if self.pattern == 'SWING' else 'guardian'
        self.attack = Attack(self, SWING if self.pattern == 'SWING' else RUSH)
        self.pattern_index += 1
        self.state = 'STARTUP'
