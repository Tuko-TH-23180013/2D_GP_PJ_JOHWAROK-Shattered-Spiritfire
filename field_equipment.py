"""필드 아이템 일회 처리, F 유지 입력, 장비창 상태. 상점 거래는 포함하지 않는다."""
from dataclasses import dataclass
from itertools import count
import random
import sdl2
from equipment import ITEMS, Equipment
import growth_settings as cfg

_ids = count()


@dataclass(eq=False)
class Drop:
    item_id: str
    x: float
    y: float
    source: str = 'reward'
    consumed: bool = False
    width: float = 24
    height: float = 24
    vy: float = 0
    vx: float = 0

    def __post_init__(self):
        self.uid = next(_ids)

    def update(self, dt, world):
        while dt>1e-9:
            step=min(dt,1/120)
            self.advance(step,world)
            dt-=step

    def advance(self,dt,world):
        old_x=self.x
        world.move_x(self,self.vx*dt)
        if abs(self.x-old_x-self.vx*dt)>1e-6:
            self.vx=0
        self.vy = max(-600, self.vy - 900 * dt)
        if world.move_y(self, self.vy * dt)[1]:
            self.vy = 0
            self.vx = 0


class FieldEquipment:
    def __init__(self):
        self.equipment = Equipment()
        self.unlocked_forms = ('basic', 'giant')  # 기존 두 폼, 영구 구매/저장은 후속.
        self.equipped_forms = ('basic','giant')
        self.special_claimed = False
        self.rng = random.Random()
        self.reset_room()

    def reset_room(self):
        from equipment_presentation import EquipmentPresentation
        self.menu = EquipmentPresentation()
        from reward_presentation import RewardPresentation
        self.presentation=RewardPresentation()
        self.drops = []
        self.chests = []
        self.chest_open = None
        self.rewarded = set()
        self.editing_form = None
        self.open = False
        self.pending = None
        self.reset_hold()

    def reset_hold(self):
        self.hold_target = None
        self.hold_time = 0

    def toggle(self,player):
        if self.open and self.pending is not None:
            drop = self.pending
            drop.x,drop.y = player.x+player.width/2-drop.width/2,player.y
            drop.vx,drop.vy = player.facing*cfg.DROP_FORWARD_SPEED,cfg.DROP_UP_SPEED
        self.editing_form = None
        self.open = not self.open
        self.pending = None
        self.reset_hold()

    def add_drop(self, item_id, player, source='equipment'):
        drop = Drop(item_id, player.x + player.width / 2 - 12, player.y, source,
                    vy=cfg.DROP_UP_SPEED,vx=player.facing*cfg.DROP_FORWARD_SPEED)
        self.drops.append(drop)
        return drop

    def nearest(self, player):
        available = [d for d in self.drops if not d.consumed
                     and abs(d.x - player.x) <= cfg.INTERACTION_DISTANCE
                     and abs(d.y - player.y) <= cfg.INTERACTION_DISTANCE]
        return min(available, key=lambda d: abs(d.x-player.x)+abs(d.y-player.y), default=None)

    def nearest_chest(self, player):
        nearby = [c for c in self.chests if not c.claimed
                  and abs(c.x-player.x) <= cfg.INTERACTION_DISTANCE
                  and abs(c.y-player.y) <= cfg.INTERACTION_DISTANCE]
        return min(nearby, key=lambda c: abs(c.x-player.x)+abs(c.y-player.y), default=None)

    def take(self, drop, player):
        if drop.consumed or drop not in self.drops:
            return False
        slots = self.equipment.slots
        if None in slots:
            self.equipment.equip(slots.index(None), drop.item_id)
            drop.consumed = True
            player.refresh_stats()
        else:
            self.pending = drop
            self.menu.selected = 0
            self.open = True
        self.reset_hold()
        return True

    def replace(self, slot, player):
        if not self.open:
            return
        drop = self.pending
        if drop is not None and (drop.consumed or drop not in self.drops):
            self.pending = None
            return
        old = self.equipment.equip(slot, drop.item_id if drop else None)
        if old:
            self.add_drop(old, player)
        if drop:
            drop.consumed = True
        self.pending = None
        player.refresh_stats()

    def update_field(self, game, dt):
        """True면 이번 입력을 아이템이 처리하여 출구 등으로 전파하지 않는다."""
        player, inputs = game.player, game.inputs
        for drop in self.drops:
            if not drop.consumed:
                drop.update(dt, game.world)
        gate=game.stage.boss_entrance
        if (game.portal_open and player.x+player.width>gate.left and player.x<gate.right
                and player.y+player.height>gate.bottom and player.y<gate.top):
            # 열린 포탈 안에서는 주변 상자/드랍이 이동 입력을 가로채지 않는다.
            self.reset_hold()
            return False
        target = self.nearest(player)
        chest = self.nearest_chest(player)
        if chest and (target is None or abs(chest.x-player.x) < abs(target.x-player.x)):
            self.reset_hold()
            if sdl2.SDLK_f in inputs.pressed:
                self.chest_open = chest
                chest.opened = True
            return True
        if inputs.focus_lost or target is not self.hold_target:
            self.reset_hold()
        if sdl2.SDLK_f in inputs.pressed and target:
            self.hold_target = target
        if self.hold_target is not None:
            target = self.hold_target
            if sdl2.SDLK_f in inputs.held:
                self.hold_time += dt
                if self.hold_time + 1e-9 >= cfg.HOLD_SECONDS:
                    if not target.consumed:
                        target.consumed = True
                        game.rewards.gain('gold',cfg.CONVERT_GOLD)
                    self.reset_hold()
            elif sdl2.SDLK_f in inputs.released:
                self.take(target, player)
                self.reset_hold()
            else:
                self.reset_hold()
            return True
        return target is not None

    def bank_drops(self, rewards):
        """정상 포탈 이동 때만 호출. 같은 드랍은 한 번만 정산한다."""
        for drop in self.drops:
            if not drop.consumed:
                drop.consumed = True
                rewards.gain('gold',cfg.CONVERT_GOLD)
        for chest in self.chests:
            if chest.kind=='item' and chest.opened and not chest.claimed:
                chest.claimed=True
                rewards.gain('gold',cfg.CONVERT_GOLD)
        self.reset_hold()

    def award(self, game):
        # Stage reward, not individual group rewards. Boss drops remain separate.
        if (game.stage.category != 'normal' or not game.room_clear
                or game.player.hp <= 0 or game.room_index in self.rewarded):
            return
        self.rewarded.add(game.room_index)
        from reward_chest import RewardChest
        from stage_portal import reward_positions
        portal = game.stage.boss_entrance
        positions=reward_positions(portal,game.room_index==0 and not self.special_claimed)
        self.chests.append(RewardChest('item', (self.rng.choice(tuple(ITEMS)),),
                                       *positions[0]))
        if game.room_index == 0 and not self.special_claimed:
            self.chests.append(RewardChest('ability', ('enlarge', 'blink'),
                                           *positions[1]))

    def can_change_ability(self, game):
        return (game.player.hp > 0 and game.encounters.finished
                and not game.player.skills.busy
                and not game.enemies and (game.boss is None or game.boss.death_done)
                and not game.projectiles and game.player.attack is None
                and game.player.dash_remaining <= 1e-9
                and game.player.switch_remaining <= 1e-9)

    def can_change_form(self, game):
        return game.stage.category in ('save','shop') and self.can_change_ability(game)

    def select_form(self, game, form):
        slot = self.editing_form
        if (slot is None or not self.open or not self.can_change_form(game)
                or form not in self.unlocked_forms or form == self.equipped_forms[1-slot]):
            return False
        old = self.equipped_forms[slot]
        forms = list(self.equipped_forms)
        forms[slot] = form
        self.equipped_forms = game.player.equipped_forms = tuple(forms)
        if game.player.weapon == old:
            game.player.weapon = form
            game.player.refresh_stats()
        self.editing_form = None
        return True
