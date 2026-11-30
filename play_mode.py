"""조화록: 장승마을 진행·전투·체크포인트 실행 루프."""

import ctypes
from dataclasses import dataclass, field
from time import perf_counter

from pico2d import pico2d as p2d
import sdl2
from player import Player
from combat_system import CombatSystem
from training_dummy import TrainingDummy
from stage import VillageStage
from camera import Camera
from checkpoint import Checkpoint
from boss import Boss
from sprite_animation import HeroAnimation
from sprite_renderer import DemoSprites
from weapon_data import WEAPONS

from settings import MAX_DT, TARGET_FPS, WINDOW_HEIGHT, WINDOW_TITLE, WINDOW_WIDTH, PHYSICS_STEP


@dataclass
class InputState:
    held: set[int] = field(default_factory=set)
    pressed: set[int] = field(default_factory=set)
    released: set[int] = field(default_factory=set)
    quit_requested: bool = False
    clicks: list = field(default_factory=list)
    focus_lost: bool = False
    mouse: tuple = (-1, -1)

    @property
    def ability_direction(self):
        return (int(sdl2.SDLK_RIGHT in self.held)-int(sdl2.SDLK_LEFT in self.held),
                int(sdl2.SDLK_UP in self.held)-int(sdl2.SDLK_DOWN in self.held))

    def collect(self, events):
        self.pressed.clear()
        self.released.clear()
        self.clicks.clear()
        self.focus_lost = False
        for event in events:
            if event.type == sdl2.SDL_QUIT:
                self.quit_requested = True
            elif event.type == sdl2.SDL_MOUSEBUTTONDOWN and event.button.button == sdl2.SDL_BUTTON_LEFT:
                self.clicks.append((event.button.x, WINDOW_HEIGHT - 1 - event.button.y))
                self.mouse = self.clicks[-1]
            elif event.type == sdl2.SDL_MOUSEMOTION:
                self.mouse = (event.motion.x, WINDOW_HEIGHT - 1 - event.motion.y)
            elif event.type == sdl2.SDL_KEYDOWN:
                key = event.key.keysym.sym
                if not event.key.repeat and key not in self.held:
                    self.pressed.add(key)
                if event.key.repeat and key not in self.held:
                    continue
                self.held.add(key)
                if key == sdl2.SDLK_q:
                    self.quit_requested = True
            elif event.type == sdl2.SDL_KEYUP:
                key = event.key.keysym.sym
                self.held.discard(key)
                self.released.add(key)
            elif (event.type == sdl2.SDL_WINDOWEVENT
                  and event.window.event == sdl2.SDL_WINDOWEVENT_FOCUS_LOST):
                self.released.update(self.held)
                self.held.clear()
                self.pressed.clear()
                self.focus_lost = True


def poll_events():
    # Pico2D 1.5.1의 get_events는 포커스 이벤트를 버리므로 SDL에서 수집한다.
    event = sdl2.SDL_Event()
    while sdl2.SDL_PollEvent(ctypes.byref(event)):
        yield event


def fit_desktop():
    width,height=ctypes.c_int(),ctypes.c_int()
    if sdl2.SDL_GetRendererOutputSize(p2d.renderer,ctypes.byref(width),ctypes.byref(height)) != 0:
        raise RuntimeError(sdl2.SDL_GetError())
    if width.value and height.value:
        if sdl2.SDL_RenderSetScale(p2d.renderer,width.value/WINDOW_WIDTH,height.value/WINDOW_HEIGHT) != 0:
            raise RuntimeError(sdl2.SDL_GetError())


def desktop_events():
    for event in poll_events():
        if event.type==sdl2.SDL_WINDOWEVENT and event.window.event==sdl2.SDL_WINDOWEVENT_SIZE_CHANGED:
            fit_desktop()
        if event.type in (sdl2.SDL_MOUSEBUTTONDOWN,sdl2.SDL_MOUSEBUTTONUP,sdl2.SDL_MOUSEMOTION):
            width,height=ctypes.c_int(),ctypes.c_int()
            sdl2.SDL_GetWindowSize(p2d.window,ctypes.byref(width),ctypes.byref(height))
            pointer=event.motion if event.type==sdl2.SDL_MOUSEMOTION else event.button
            pointer.x=pointer.x*WINDOW_WIDTH//max(1,width.value)
            pointer.y=pointer.y*WINDOW_HEIGHT//max(1,height.value)
        yield event


class Game:
    def __init__(self):
        self.inputs = InputState()
        from pause_menu import PauseMenu
        self.pause = PauseMenu()
        self.elapsed = 0.0
        self.stage = VillageStage()
        self.world = self.stage.create_world()
        self.camera = Camera(self.stage.width)
        self.checkpoint = Checkpoint(self.stage.checkpoint_spawn)
        self.at_boss_gate = False
        self.player = Player()
        self.combat = CombatSystem()
        self.dummy = TrainingDummy()
        self.enemies = self.stage.create_enemies()
        self.boss = None
        self.boss_active = False
        self.victory = False
        self.hero_animation = HeroAnimation()
        self.visuals = None  # 테스트는 창 없이 구성 가능. 첫 draw에서만 로드.
        self.show_hitboxes = False

    def release_assets(self):
        sdl2.SDL_ShowCursor(sdl2.SDL_ENABLE)
        if self.visuals is not None:
            self.visuals.intro_audio.stop()
            canvas = getattr(self.visuals.hud, 'equipment_canvas', None)
            if canvas is not None:
                canvas.close()
        self.visuals = None

    def start_boss(self):
        if not self.at_boss_gate or self.boss_active or self.player.hp <= 0:
            return False
        hp, weapon = self.player.hp, self.player.weapon
        self.player = Player(*self.stage.arena_spawn, weapon=weapon)
        self.hero_animation = HeroAnimation()
        self.player.hp = hp
        self.boss = Boss()
        self.boss_active = True
        self.world.solids.append(self.stage.arena_barrier)
        self.inputs.held.clear()
        self.inputs.pressed.clear()
        self.camera.follow(self.player)
        return True

    def restart(self):
        active = self.checkpoint.active
        visuals, hitboxes = self.visuals, self.show_hitboxes
        self.__init__()
        self.visuals, self.show_hitboxes = visuals, hitboxes
        if active:
            self.checkpoint.active = True
            self.player.x, self.player.y = self.checkpoint.spawn
        self.camera.follow(self.player)

    def update(self, dt):
        if self.pause.update(self.inputs, self.restart):
            return
        if sdl2.SDLK_F2 in self.inputs.pressed:
            self.show_hitboxes = not self.show_hitboxes
        if sdl2.SDLK_r in self.inputs.pressed:
            self.restart()
            return
        if self.player.hp <= 0 or self.victory:
            return
        self.elapsed += dt
        previous_x = self.player.x
        direction = (int(sdl2.SDLK_RIGHT in self.inputs.held)
                     - int(sdl2.SDLK_LEFT in self.inputs.held))
        self.combat.begin_frame()
        remaining = dt
        first = True
        while remaining > 1e-9:
            step = min(remaining, PHYSICS_STEP)
            remaining -= step
            self.combat.update_target(self.player, step)
            self.player.update(step, direction, first and sdl2.SDLK_c in self.inputs.pressed,
                               self.world, down_held=sdl2.SDLK_DOWN in self.inputs.held,
                               dash_pressed=first and sdl2.SDLK_z in self.inputs.pressed,
                               attack_pressed=first and sdl2.SDLK_x in self.inputs.pressed,
                               switch_pressed=first and sdl2.SDLK_SPACE in self.inputs.pressed,
                               skill_a_pressed=first and sdl2.SDLK_a in self.inputs.pressed,
                               skill_s_pressed=first and sdl2.SDLK_s in self.inputs.pressed,
                               skill_s_held=sdl2.SDLK_s in self.inputs.held,
                               skill_s_released=first and not self.inputs.focus_lost and sdl2.SDLK_s in self.inputs.released)
            self.combat.update_target(self.dummy, step)
            for enemy in self.enemies:
                self.combat.update_target(enemy, step)
                enemy.update(step, self.player, self.world)
            if self.boss_active:
                self.combat.update_target(self.boss, step)
                self.boss.update(step, self.player, self.world)
            if self.player.attack is not None:
                targets = [self.dummy, *self.enemies]
                if self.boss_active:
                    targets.append(self.boss)
                self.combat.resolve([self.player.attack], targets)
            if self.boss_active and self.boss.hp <= 0:
                self.victory = True
                self.player.attack = None
                self.player.attack_queued = self.player.switch_queued = False
                for enemy in self.enemies:
                    enemy.attack = None
                break
            for enemy in self.enemies:
                if enemy.attack is not None:
                    self.combat.resolve([enemy.attack], [self.player])
            if self.boss_active and self.boss.attack is not None:
                self.combat.resolve([self.boss.attack], [self.player])
            # 순회가 끝난 뒤 사망 객체를 제거한다.
            self.enemies = [enemy for enemy in self.enemies if enemy.hp > 0]
            if self.player.hp <= 0:
                for enemy in self.enemies:
                    enemy.attack = None
                    enemy.state = "IDLE"
                if self.boss is not None:
                    self.boss.attack = None
                break
            first = False
        self.camera.follow(self.player)
        self.hero_animation.update(self.player, dt, previous_x)
        self.at_boss_gate = (self.player.hp > 0
                            and self.player.x + self.player.width >= self.stage.boss_entrance.left
                            and self.player.x <= self.stage.boss_entrance.right
                            and self.player.y < self.stage.boss_entrance.top)
        if sdl2.SDLK_UP in self.inputs.pressed:
            self.checkpoint.activate(self.player)
            self.start_boss()

    def draw(self):
        from cursor_visibility import sync_cursor
        sync_cursor(self,p2d.window)
        if self.visuals is None:
            self.visuals = DemoSprites()
        if getattr(self, 'room_index', 0) < 0:
            from gamtu import draw
            draw(self)
            return
        def draw_world(left, bottom, right, top, *color, **kwargs):
            p2d.draw_rectangle(*self.camera.screen_rect(left, bottom, right, top),
                              *color, **kwargs)

        # 내부 좌표는 왼쪽 아래 원점, 픽셀 단위. 이후 속도는 픽셀/초.
        p2d.clear_canvas()
        p2d.draw_rectangle(0, 0, WINDOW_WIDTH - 1, WINDOW_HEIGHT - 1,
                          24, 28, 36, filled=True)
        from environment_visual import enabled as environment_enabled
        decorated = hasattr(self,'room_index') and environment_enabled(self.stage)
        if getattr(self.stage,'category',None) in ('save','shop'):
            from shop import draw_lining
            draw_lining(self)
        elif decorated:
            self.visuals.environment.draw_background(self.stage,self.camera)
            intro=getattr(self,'intro',None)
            self.visuals.environment.draw_props(self.stage,self.camera,intro.gust if intro else 0.)
            if self.stage.art_theme=='granary':
                from hahoe_precinct import draw_granary_arrival
                draw_granary_arrival(self.visuals.granary_link,self.stage,self.camera)
            self.visuals.environment.draw_terrain(self.stage,self.world,self.camera)
        else:
            self.visuals.draw_background(self.camera)
            for solid in self.world.solids:
                color = getattr(self.stage,'theme',(110,170,140)) if solid.one_way else (95,110,125)
                draw_world(solid.left, solid.bottom, solid.right, solid.top,
                                  *color, filled=True)
        player = self.player
        if getattr(self.stage,'category',None) in ('save','shop'):
            from shop import draw_stalls
            draw_stalls(self)
        # 지역 표식은 충돌하지 않는 임시 장승/문 형태다.
        for start, _ in self.stage.regions[1:]:
            draw_world(start, 100, start + 20, 195, 100, 70, 45, filled=True)
            draw_world(start - 12, 165, start + 32, 175, 160, 130, 70, filled=True)
        gate = self.stage.boss_entrance
        if hasattr(self,'room_index'):
            import market_gate
            market = market_gate.is_market(self.room_index)
            leads_to_market = market_gate.is_market(self.room_index+1)
            if market or (self.market_arrival and self.stage.category!='approach'):
                sx,sy = self.stage.start_position
                market_gate.draw(self,sx+18,sy,0)
            if self.stage.category=='normal':
                from stage_portal import draw_altar
                draw_altar(self.visuals.altar_image,gate,self.camera,
                           ability=self.room_index==0,opened=self.portal_open)
                if leads_to_market:
                    market_gate.draw(self,(gate.left+gate.right)/2,gate.bottom,self.portal_visual.progress)
                else:
                    self.portal_visual.draw(self.visuals.portal_image,gate,self.camera)
                from stage_portal import draw_reward_chest
                for chest in self.gear.chests:
                    draw_reward_chest(self.visuals.chest_image,chest,self.camera)
            elif self.stage.category=='approach':
                from guardian_gate import draw as draw_guardian_gate
                draw_guardian_gate(self,gate)
            elif market:
                market_gate.draw(self,(gate.left+gate.right)/2,gate.bottom,1)
            elif self.stage.category=='passage':
                from hahoe_precinct import draw_gate
                draw_gate(self.visuals.hahoe_gate,gate,self.gate_opening,self.camera)
            elif self.stage.art_theme=='hahoe_arena':
                from hahoe_precinct import draw_threshold, draw_granary_departure
                draw_threshold(self.visuals.hahoe_gate,gate,self.camera,1,self.portal_visual.progress,190)
                draw_granary_departure(self.visuals.granary_link,gate,self.camera,self.portal_visual.progress)
            elif self.stage.category not in ('approach','main'):
                from stage_portal import draw_portal
                draw_portal(gate,self.camera,self.portal_open,self.elapsed)
        else:
            draw_world(gate.left, gate.bottom, gate.right, gate.top, 170, 95, 180)
        cx, cy = self.checkpoint.spawn
        cp_color = (90, 245, 190) if self.checkpoint.active else (80, 130, 190)
        if not decorated:
            draw_world(cx - 16, cy, cx + 16, cy + 110, *cp_color, filled=True)
            draw_world(cx - 32, cy + 75, cx + 32, cy + 90, *cp_color, filled=True)
        if not hasattr(self, 'room_index') and self.checkpoint.can_activate(player) and not self.checkpoint.active:
            draw_world(cx - 4, cy + 125, cx + 4, cy + 150, 240, 240, 170, filled=True)
            draw_world(cx - 12, cy + 138, cx + 12, cy + 145, 240, 240, 170, filled=True)
        # 거대 스킬 시전/명중 이펙트 뒤에 적·예고·플레이어를 그린다.
        from giant_skill_visual import draw as draw_giant_skill
        from giant_skill_effects import hits as draw_giant_hits
        if player.hp>0:
            draw_giant_skill(self.visuals,player,self.camera,effects_only=True)
            draw_giant_hits(self.visuals,player,self.camera)
            from basic_skill_hits import draw as draw_basic_hits
            draw_basic_hits(self.visuals,player,self.camera)
            from normal_attack_hits import draw as draw_normal_hits
            draw_normal_hits(player,self.camera)
        if getattr(self.boss,'kind',None)=='hahoe' and self.boss.death_done:
            # 마지막 검과 탈은 남은 방의 배경 소품으로만 그린다.
            from hahoe_visual import draw as draw_remains
            draw_remains(self.visuals,self.boss,self.camera)
        visible_enemies = self.enemies + ([self.boss] if self.boss_active and
                         (self.boss.hp > 0 or (hasattr(self.boss, 'death_done') and not self.boss.death_done)) else [])
        for shot in getattr(self,'projectiles',()):
            if getattr(shot,'kind','')=='hahoe_wave':
                from hahoe_wave import draw as draw_wave
                draw_wave(shot,self.camera)
        for enemy in visible_enemies:
            if enemy is self.boss and getattr(self,'intro',None) is not None:
                from hahoe_intro import draw_actor
                draw_actor(self.visuals,self)
                continue
            if getattr(enemy,'scene',None) in ('entrance','fusion'):
                self.visuals.draw_monster(enemy,self.camera)
                continue
            self.visuals.draw_attack_telegraph(enemy, self.camera)
            from skill_stun_visual import draw as draw_skill_stun
            draw_skill_stun(enemy,self.camera)
            if hasattr(enemy, 'kind'):
                self.visuals.draw_monster(enemy, self.camera)
                if enemy.hp <= 0:
                    continue
            color = {"STARTUP": (240, 210, 65), "ACTIVE": (245, 75, 60),
                     "RECOVERY": (125, 90, 105), "STAGGER": (190, 90, 235)}.get(
                         enemy.state, (190, 90, 70))
            if enemy.hit_flash > 0:
                color = (255, 230, 220)
            if isinstance(enemy, Boss):
                if enemy.state in ("DOWN", "WAKE"):
                    color = (100, 100, 210) if enemy.state == "DOWN" else (150, 130, 210)
                elif enemy.state == "STARTUP":
                    color = (240, 200, 65) if enemy.pattern == "SWING" else (230, 100, 220)
            if not hasattr(enemy, 'kind'):
                draw_world(enemy.x, enemy.y, enemy.x + enemy.width,
                           enemy.y + enemy.height, *color, filled=True)
            else:
                draw_world(enemy.x, enemy.y - 4, enemy.x + enemy.width,
                           enemy.y - 1, *color, filled=True)
                if self.show_hitboxes:
                    draw_world(enemy.x, enemy.y, enemy.x + enemy.width,
                               enemy.y + enemy.height, 255, 215, 90)
            draw_world(enemy.x, enemy.y + enemy.height + 9,
                              enemy.x + enemy.width * enemy.hp / enemy.max_hp,
                              enemy.y + enemy.height + 15, 240, 65, 65, filled=True)
            if enemy.stagger_limit is not None and enemy.stagger > 0:
                draw_world(enemy.x, enemy.y + enemy.height + 19,
                                  enemy.x + enemy.width * enemy.stagger / enemy.stagger_limit,
                                  enemy.y + enemy.height + 24, 180, 80, 230, filled=True)
            if (enemy.attack is not None and enemy.attack.phase == "ACTIVE"
                    and (not hasattr(enemy, 'kind') or self.show_hitboxes)):
                box = enemy.attack.bounds
                draw_world(box.left, box.bottom, box.right, box.top, 255, 70, 70)
        for shot in getattr(self, 'projectiles', ()):
            if getattr(shot,'kind','')=='hahoe_wave':
                continue
            self.visuals.draw_normal_trail('ember', shot.bounds, shot.facing,
                                          (shot.elapsed * 6) % 1, self.camera)
        dummy = self.dummy
        self.visuals.draw_dummy(dummy, self.camera)
        draw_world(dummy.x - 10, 205, dummy.x + 70, 213, 70, 40, 40, filled=True)
        if dummy.hp > 0:
            draw_world(dummy.x - 10, 205,
                              dummy.x - 10 + 80 * dummy.hp / dummy.max_hp,
                              213, 220, 85, 85, filled=True)
        if dummy.stagger > 0:
            draw_world(dummy.x - 10, 192,
                              dummy.x - 10 + 80 * dummy.stagger / dummy.stagger_limit,
                              198, 190, 110, 245, filled=True)
        if self.show_hitboxes and player.attack is not None and player.attack.phase == "ACTIVE":
            box = player.attack.bounds
            draw_world(box.left, box.bottom, box.right, box.top, 255, 130, 50)
        for hazard in self.world.hazards:
            draw_world(hazard.left, hazard.bottom, hazard.right, hazard.top,
                              180, 55, 65, filled=True)
        color = (90, 160, 240) if player.grounded else (100, 230, 160)
        if player.hit_flash > 0:
            color = (255, 85, 95)
        elif player.invulnerable:
            color = (245, 245, 255)
        elif player.hazard_exposed:
            color = (255, 80, 90)
        elif player.dash_remaining > 1e-9:
            color = (255, 180, 70)
        if player.switch_remaining > 0:
            # 에셋 도입 전 사각형 불꽃으로 표시하는 임시 도깨비불 연출.
            for index in range(5):
                flame_x = player.x - 12 + index * 15
                rise = ((self.elapsed * 120 + index * 11) % 30)
                draw_world(flame_x, player.y - 4 + rise,
                                  flame_x + 8, player.y + 30 + rise,
                                  50, 170, 250, filled=True)
                draw_world(flame_x + 2, player.y + rise,
                                  flame_x + 6, player.y + 18 + rise,
                                  170, 250, 250, filled=True)
        if hasattr(self, 'rewards'):
            self.visuals.draw_vitality_orbs(self.rewards.orbs, self.camera)
            from currency_visuals import draw_icon
            for drop in self.rewards.currency_drops:
                draw_icon(drop.kind, *self.camera.screen_point(drop.x+6,drop.y+6), 16*self.camera.zoom)
        life = getattr(self,'life',None)
        if life is not None:
            from life_visual import draw as draw_life
            draw_life(self.visuals.life_images,life,self.camera)
        else:
            self.visuals.draw_dash_effect(player,self.hero_animation,self.camera)
            self.visuals.draw_blink_ghosts(player.abilities.effects,self.camera)
            self.visuals.draw_hero(player, self.hero_animation, self.camera)
        self.visuals.draw_basic_effect(player,self.camera)
        self.visuals.draw_giant_effect(player,self.camera,self.world)
        from ability_visual import draw_effects
        draw_effects(player.abilities.effects,self.camera)
        # 데모 포즈와 독립적인 기존 충돌/무적 상태를 확인할 수 있다.
        if life is None:
            draw_world(player.x, player.y - 3, player.x + player.width,
                       player.y - 1, *color, filled=True)
        if self.show_hitboxes:
            draw_world(player.x, player.y, player.x + player.width,
                       player.y + player.height, 255, 215, 90)
            hurt = player.hurt_bounds
            draw_world(hurt.left, hurt.bottom, hurt.right, hurt.top, 255, 100, 170)
        if self.show_hitboxes and player.attack is not None:
            phase_color = {"STARTUP": (245, 220, 70), "ACTIVE": (255, 130, 50),
                           "RECOVERY": (140, 130, 180)}[player.attack.phase]
            draw_world(player.x, player.y + player.height + 14,
                              player.x + player.width, player.y + player.height + 20,
                              *phase_color, filled=True)
        if self.victory and not hasattr(self, "room_index"):
            p2d.draw_rectangle(410, 290, 870, 430, 20, 65, 50, filled=True)
            p2d.draw_rectangle(410, 290, 870, 430, 100, 245, 180)
        elif player.hp <= 0 and not hasattr(self,'room_index'):
            # 제목 표시줄에 재시작 안내, 화면에는 사망 상태를 나타내는 붉은 패널.
            p2d.draw_rectangle(450, 300, 830, 420, 65, 20, 30, filled=True)
            p2d.draw_rectangle(450, 300, 830, 420, 230, 70, 90)
            p2d.draw_rectangle(628, 325, 652, 395, 230, 70, 90, filled=True)
            p2d.draw_rectangle(605, 348, 675, 372, 230, 70, 90, filled=True)
        self.visuals.draw_labels(self)
        if getattr(self,'crossing',None) and not self.pause.state:
            self.crossing.draw(self)
        p2d.update_canvas()


class MapGame(Game):
    """실행 기본 모드. 기존 Game은 이전 장승마을 회귀 검사용으로 보존한다."""
    def __init__(self, *, start_at_home=False, profile_path=None):
        super().__init__()
        self.play_seconds = 0.0
        self.saved_room = None
        self.revive_available = False
        self.retry_room = None
        self.cleared_rooms = set()
        self.seen_intros = set()  # 실행 세션 동안 유지. 새 판도 재관람을 강요하지 않는다.
        self.projectiles = []
        from reward_system import RewardSystem
        from archive_menu import Chronicle
        self.chronicle = Chronicle(profile_path)
        self.rewards = RewardSystem()
        self.rewards.jade = self.chronicle.jade
        self.rewards.save_jade = self.chronicle.save
        from field_equipment import FieldEquipment
        self.gear = FieldEquipment()
        from special_abilities import Abilities
        self.abilities = Abilities()
        self.run_dead = False
        self.shops = {}
        self.resident_turns = {}
        from gamtu import HOME
        self.enter_room(HOME if start_at_home else 0)

    @property
    def room_clear(self):
        return (self.encounters.finished and not self.enemies
                and (self.boss is None or self.boss.death_done))

    @property
    def portal_open(self):
        if self.stage.category == 'normal':
            return (self.room_clear and self.room_index in self.gear.rewarded
                    and bool(self.gear.chests)
                    and all(chest.opened for chest in self.gear.chests))
        return self.stage.category in ('save','shop') or self.room_clear

    def enter_room(self, index, hp=None, weapon='basic', *, play_intro=False, reviving=False):
        # 직접 진입은 검사/도구용. 실제 문·포탈 이동은 play_intro=True로 호출한다.
        skills = self.player.skills
        skills.cancel(self.player)
        from map_route import ROOMS
        from encounter_flow import EncounterFlow
        self.room_index = index
        self.market_arrival = False
        self.crossing = None
        self.room_started_at = self.elapsed
        self.talking_to = None
        self.shop_menu = None
        self.shop_message = ''
        self.archive_open = False
        self.archive_message = ""
        self.departure_open = False
        self.life = None
        self.gear.reset_room()
        if self.player.hp > 0:
            self.rewards.bank_pending()
        self.rewards.reset_room()
        from gamtu import HOME, ROOMS as prelude_rooms
        self.stage = prelude_rooms[index] if index < 0 else ROOMS[index]
        if self.stage.category in ('save','shop') and index not in self.shops:
            from shop import Shop
            self.shops[index] = Shop()
        from hahoe_precinct import GateOpening
        self.gate_opening=GateOpening()
        if self.stage.category in ('save','shop') and not reviving:
            self.saved_room = index
            self.revive_available = True
        from stage_portal import PortalVisual
        self.portal_visual=PortalVisual()
        self.abilities.effects.clear()
        self.world = self.stage.create_world()
        self.combat.world = self.world
        self.camera = Camera(self.stage.width, zoom=self.stage.camera_zoom,
                             ground_screen_y=140, vertical_follow=True,
                             follow_screen_y=440 if self.stage.height > 720 else 620)
        switch_cooldown = self.player.switch_cooldown
        self.player = Player(*self.stage.start_position, weapon=weapon if weapon in self.gear.equipped_forms else self.gear.equipped_forms[0])
        self.player.equipped_forms = self.gear.equipped_forms
        self.player.temper_levels = self.rewards.temper_levels
        self.player.switch_cooldown = switch_cooldown
        if index < 0:
            self.camera.vertical_follow = False
            self.camera.ground_screen_y = 161 if index == HOME else 194
        if index == HOME:
            from life_visual import LifeVisual
            self.life = LifeVisual('reviving', weapon, 1, self.player.x, self.player.y)
        self.player.skills = skills
        self.player.techniques = self.chronicle.enabled
        self.player.spawn_protected = self.stage.category == 'normal'
        self.player.equipment = self.gear.equipment
        self.player.abilities = self.abilities
        self.player.refresh_stats()
        if hp is not None:
            self.player.hp = min(hp, self.player.max_hp)
        self.hero_animation = HeroAnimation()
        self.enemies = self.stage.create_enemies()
        self.encounters = EncounterFlow(self.stage.encounters, self.enemies)
        self.boss = self.stage.create_boss()
        if hasattr(self.boss,'phase_number'):
            self.boss.sync_limbs(self.world,self.player)
            if play_intro:
                self.boss.start_scene('entrance')
        self.boss_active = self.boss is not None
        self.intro = None
        if play_intro and getattr(self.boss,'kind',None)=='hahoe':
            from hahoe_intro import Introduction
            self.intro=Introduction(short='hahoe' in self.seen_intros)
            self.boss.facing=-1
        self.dummy = TrainingDummy()
        self.dummy.hp = 0
        self.dummy.x = -1000
        self.checkpoint = Checkpoint((640, 100) if self.stage.category in ('save','shop') else (-1000, 100))
        self.checkpoint.active = self.stage.category in ('save','shop') and self.revive_available
        self.projectiles.clear()
        self.at_boss_gate = self.victory = False
        self.inputs = InputState()
        self.camera.follow(self.player)

    def restart(self):
        self.clear_run()
        self.play_seconds = 0.0
        self.run_dead = False
        self.enter_room(0)

    def clear_run(self):
        self.player.switch_cooldown = 0.0
        self.shops.clear()
        from combat_skills import CombatSkills
        self.player.skills.cancel(self.player)
        self.player.skills = CombatSkills()
        from field_equipment import FieldEquipment
        from special_abilities import Abilities
        unlocked_forms = self.gear.unlocked_forms
        self.gear = FieldEquipment()
        self.gear.unlocked_forms = unlocked_forms
        self.abilities = Abilities()
        self.rewards.reset_run()
        self.player.temper_levels = self.rewards.temper_levels
        self.saved_room = None
        self.revive_available = False
        self.retry_room = None
        self.cleared_rooms = set()
        self.player.equipment = self.gear.equipment
        self.player.abilities = self.abilities
        self.player.refresh_stats()
        self.run_dead = True

    def return_home(self):
        from gamtu import HOME
        if self.victory:
            self.rewards.bank_pending()
        self.clear_run()
        self.play_seconds = 0.0
        self.run_dead = False
        self.enter_room(HOME)

    def handle_death(self):
        from life_visual import LifeVisual
        if self.life is not None:
            return
        self.player.skills.cancel(self.player)
        cue = LifeVisual('dying',self.player.weapon,self.player.facing,
                         self.player.x,self.player.y,
                         self.revive_available and self.saved_room is not None and not self.victory)
        self.player.attack = None
        self.player.attack_queued = self.player.switch_queued = False
        self.player.dash_remaining = self.player.switch_remaining = 0
        self.abilities.effects.clear()
        self.projectiles.clear()
        for actor in self.enemies+([self.boss] if self.boss else []):
            if getattr(actor, "spirit", None) and actor.spirit.mode:
                actor.spirit.stop(actor)
                actor.state = "NORMAL"
            actor.attack = None
        self.gear.open = False
        self.gear.menu.progress = 0
        self.gear.chest_open = None
        self.inputs = InputState()
        if not cue.can_revive:
            cue.items = tuple(item for item in self.gear.equipment.slots if item)
            cue.inscriptions = tuple(self.gear.equipment.counts().items())
            self.clear_run()
        self.life = cue

    def finish_death(self):
        """One regional retry: keep collected growth, replay the failed room fresh."""
        if self.revive_available and self.saved_room is not None and not self.victory:
            self.revive_available = False
            self.retry_room = self.room_index if self.stage.category not in ('save','shop') else None
            self.cleared_rooms.discard(self.room_index)
            weapon = self.player.weapon
            facing = self.life.facing
            self.abilities.giant_remaining = 0
            self.abilities.cooldowns = dict.fromkeys(self.abilities.cooldowns, 0.0)
            self.enter_room(self.saved_room, weapon=weapon, reviving=True)
            self.player.hp = self.player.max_hp
            self.player.x, self.player.y = self.checkpoint.spawn
            self.player.grounded = True
            self.player.facing = facing
            self.camera.follow(self.player)
            from life_visual import LifeVisual
            self.life = LifeVisual('reviving',weapon,self.player.facing,
                                   self.player.x,self.player.y)
        else:
            self.life.state = 'dead'

    def update_life(self,dt):
        from life_visual import DEATH_SECONDS,REVIVE_SECONDS
        cue=self.life
        cue.update(dt,self.world)
        self.player.x,self.player.y=cue.x,cue.y
        self.camera.follow(self.player)
        if cue.state=='dying' and cue.age>=DEATH_SECONDS and cue.vy==0:
            self.finish_death()
        elif cue.state=='reviving' and cue.age>=REVIVE_SECONDS:
            self.life=None
            self.inputs=InputState()

    def update(self, dt):
        if self.visuals is not None:
            self.visuals.intro_audio.sync(self.intro,self.pause.state is not None)
        if self.life and self.life.state == 'dead':
            if self.inputs.pressed and not self.inputs.quit_requested and sdl2.SDLK_q not in self.inputs.pressed:
                self.return_home()
            return
        if self.run_dead and self.life:
            self.update_life(dt)
            return
        if self.player.hp <= 0 and not self.revive_available and not self.life and not self.victory and self.intro is None:
            self.handle_death()
            return
        if self.archive_open:
            self.chronicle.stamp_age = min(1,self.chronicle.stamp_age+dt)
            self.chronicle.update_menu(self)
            return
        if self.departure_open:
            from departure_map import update
            update(self)
            return
        if self.shop_menu:
            from shop import update_menu
            update_menu(self,dt)
            return
        if self.gear.editing_form is not None and sdl2.SDLK_ESCAPE in self.inputs.pressed:
            self.gear.editing_form = None
            return
        if self.pause.update(self.inputs, self.return_home):
            if self.visuals is not None:
                self.visuals.intro_audio.sync(self.intro,self.pause.state is not None)
            return
        if self.victory:
            self.rewards.update(dt,self.world,self.player)
            self.return_delay -= dt
            if self.return_delay <= 0:
                self.return_home()
            return
        if self.crossing:
            self.crossing.update(self,dt)
            return
        if sdl2.SDLK_r in self.inputs.pressed:
            self.restart()
            return
        if self.room_index < 0:
            from gamtu import update
            update(self, dt)
            return
        if self.gate_opening.opening:
            if self.gate_opening.update(dt):
                self.gear.bank_drops(self.rewards)
                self.enter_room(self.room_index+1,hp=self.player.hp,weapon=self.player.weapon,play_intro=True)
            return
        if self.intro is not None:
            # 외부 상태 변경/검사로 이미 사망했다면 컷신보다 사망 처리를 우선한다.
            if self.player.hp<=0 or self.boss.hp<=0:
                self.intro=None
                self.camera.zoom=self.stage.camera_zoom
                self.camera.shake=(0.,0.)
                self.camera.follow(self.player)
                if self.visuals is not None:self.visuals.intro_audio.stop()
                if self.player.hp<=0:self.handle_death()
                return
            if self.intro.update(dt,sdl2.SDLK_f in self.inputs.held):
                self.seen_intros.add('hahoe')
                self.intro=None
                self.inputs=InputState()
                self.camera.zoom=self.stage.camera_zoom
                self.camera.shake=(0.,0.)
                self.camera.follow(self.player)
                if self.visuals is not None:self.visuals.intro_audio.stop()
            else:
                self.intro.camera(self)
            return
        if self.life is not None:
            self.camera.shake=(0.,0.)
            self.update_life(dt)
            return
        if self.player.hp <= 0 and not self.run_dead:
            self.handle_death()
            return
        if self.gear.presentation.tick(dt,self.gear.chest_open) and not self.gear.open:
            return
        if self.gear.chest_open is not None:
            if sdl2.SDLK_TAB in self.inputs.pressed:
                self.gear.chest_open = None
                self.gear.reset_hold()
            else:
                from reward_chest_ui import handle_clicks
                handle_clicks(self)
            return
        if sdl2.SDLK_TAB in self.inputs.pressed and self.player.hp > 0:
            self.gear.toggle(self.player)
            self.gear.menu.tick(dt, self.gear.open)
            return
        if self.gear.menu.tick(dt, self.gear.open):
            from equipment_ui import handle_clicks
            if self.gear.open:
                handle_clicks(self)
            return
        if sdl2.SDLK_F2 in self.inputs.pressed:
            self.show_hitboxes = not self.show_hitboxes
        if self.player.hp <= 0:
            return
        feedback=self.player.skills.feedback
        stopped=feedback.tick(dt)
        self.camera.shake=feedback.offset
        if stopped:
            return
        item_interaction = self.gear.update_field(self, dt)
        if not item_interaction and sdl2.SDLK_f in self.inputs.pressed:
            from shop import nearby, VOICES
            self.shop_menu = nearby(self)
            if self.shop_menu:
                self.shop_message = ''
                if self.shop_menu == 'forge':
                    self.forge_preview = self.player.weapon
                    self.camera.x = 0  # 작업대 오른쪽에 실제 단야·모루·화로를 함께 보여준다.
                if self.shop_menu in VOICES:
                    turns = self.shops[self.room_index].chat_turn
                    from npc_dialogue import speak
                    self.shop_message = speak(self.shop_menu, turns)
                return
        if self.gear.open or self.gear.chest_open is not None:
            return
        if getattr(self.boss,'scene',None) and self.boss.hp>0:
            self.player.skills.cancel(self.player)
            self.player.attack=None
            self.projectiles.clear()
            entering = self.boss.scene=='entrance'
            if entering:
                old_x = self.player.x
                walk_time = max(0, min(dt, 1.65-self.boss.scene_time))
                self.world.move_x(self.player, 85*walk_time)
                self.player.grounded = True
                self.hero_animation.update(self.player, dt, old_x)
                from sacred_tree import ENTRANCE_SECONDS, REVEAL_TIME
                from math import sin, cos
                age=self.boss.scene_time+dt
                pulse=max(0,1-abs(age-REVEAL_TIME)/.24)
                self.camera.shake=(sin(age*104)*4*pulse,cos(age*91)*3*pulse)
                progress = min(1,age/ENTRANCE_SECONDS)
                self.camera.zoom = self.stage.camera_zoom*(.86+.14*progress*progress*(3-2*progress))
            self.boss.update(dt,self.player,self.world)
            self.boss.sync_limbs(self.world,self.player)
            focus=self.boss.x+self.boss.width/2-self.camera.visible_width/2
            if entering:
                self.camera.follow(self.player)
            else:
                self.camera.x=max(0,min(self.stage.width-self.camera.visible_width,focus))
            return
        self.play_seconds += dt
        self.elapsed += dt
        previous_x = self.player.x
        direction = int(sdl2.SDLK_RIGHT in self.inputs.held) - int(sdl2.SDLK_LEFT in self.inputs.held)
        self.combat.begin_frame()
        remaining, first = dt, True
        while remaining > 1e-9:
            step = min(remaining, PHYSICS_STEP)
            remaining -= step
            self.combat.update_target(self.player, step)
            if (first and self.inputs.pressed & {sdl2.SDLK_LSHIFT, sdl2.SDLK_RSHIFT}
                    and not self.inputs.pressed & {sdl2.SDLK_x, sdl2.SDLK_z, sdl2.SDLK_SPACE, sdl2.SDLK_a, sdl2.SDLK_s}):
                if direction:
                    self.player.facing = 1 if direction > 0 else -1
                self.abilities.use(self.player, self.world, self.inputs.ability_direction)
            self.player.update(step, direction, first and sdl2.SDLK_c in self.inputs.pressed,
                               self.world, down_held=sdl2.SDLK_DOWN in self.inputs.held,
                               dash_pressed=first and sdl2.SDLK_z in self.inputs.pressed,
                               attack_pressed=first and sdl2.SDLK_x in self.inputs.pressed,
                               switch_pressed=first and sdl2.SDLK_SPACE in self.inputs.pressed,
                               skill_a_pressed=first and sdl2.SDLK_a in self.inputs.pressed,
                               skill_s_pressed=first and sdl2.SDLK_s in self.inputs.pressed,
                               skill_s_held=sdl2.SDLK_s in self.inputs.held,
                               skill_s_released=first and not self.inputs.focus_lost and sdl2.SDLK_s in self.inputs.released)
            actors = self.enemies + ([self.boss] if self.boss else [])
            if getattr(self.player,'spawn_protected',False):
                from encounter_settings import SPAWN_CALM_RADIUS
                sx,sy = self.stage.start_position
                if ((self.player.x-sx)**2+(self.player.y-sy)**2 > SPAWN_CALM_RADIUS**2
                        or self.player.attack is not None or self.player.skills.busy):
                    self.player.spawn_protected = False
            for actor in actors:
                self.combat.update_target(actor, step)
                actor.update(step, self.player, self.world)
                if hasattr(actor,'sync_limbs'):
                    actor.sync_limbs(self.world,self.player)
                self.projectiles.extend(actor.projectiles)
                actor.projectiles.clear()
            if self.player.attack:
                self.combat.resolve([self.player.attack], actors)
            for actor in actors:
                if actor.attack:
                    self.combat.resolve([actor.attack], [self.player])
            for shot in self.projectiles:
                shot.update(step, self.world)
                self.combat.resolve([shot], [self.player])
            self.projectiles = [s for s in self.projectiles if s.phase == 'ACTIVE' and not s.hit_targets]
            self.rewards.collect_defeats(actors, self.boss, self.stage.category, self.player)
            self.rewards.update(step, self.world, self.player)
            self.enemies = [e for e in self.enemies if not e.death_done]
            self.enemies.extend(self.encounters.update(self.player, self.enemies, self.world))
            self.gear.award(self)
            if self.player.hp <= 0:
                for actor in actors:
                    actor.attack = None
                self.projectiles.clear()
                self.handle_death()
                return
            first = False
        if self.stage.category=='normal':
            # Leave headroom for the physical portal near the exit, without zooming.
            portal=self.stage.boss_entrance
            distance=abs(self.player.x+self.player.width/2-(portal.left+portal.right)/2)
            self.camera.follow_screen_y=440-70*max(0,1-distance/400)
        self.camera.follow(self.player)
        self.hero_animation.update(self.player, dt, previous_x)
        if self.room_clear:
            self.cleared_rooms.add(self.room_index)
            if self.stage.category in ("mid","main") and self.stage.category not in self.chronicle.milestones:
                self.chronicle.milestones.add(self.stage.category)
                self.chronicle.save(self.rewards.jade)
            if self.stage.category == 'main':
                self.victory = True
                self.return_delay = 2.4
                self.player.skills.cancel(self.player)
                self.player.attack = None
                self.player.attack_queued = self.player.switch_queued = False
                self.projectiles.clear()
        from market_gate import is_market
        if (self.stage.category == "normal" and self.portal_open and is_market(self.room_index + 1)
                and self.room_index not in self.rewards.scrap_altars):
            self.rewards.gain('scrap',1 if self.rewards.scrap_altars else 2)
            self.rewards.scrap_altars.add(self.room_index)
        self.portal_visual.update(dt,self.portal_open)
        gate = self.stage.boss_entrance
        self.at_boss_gate = (self.player.x + self.player.width > gate.left
                            and self.player.x < gate.right
                            and self.player.y + self.player.height > gate.bottom
                            and self.player.y < gate.top and self.player.grounded)
        if sdl2.SDLK_f in self.inputs.pressed and not item_interaction and self.player.hp > 0 and not self.victory:
            if self.at_boss_gate and self.portal_open:
                if self.stage.category in ('passage','approach'):
                    self.gate_opening.opening=True
                    self.player.skills.cancel(self.player)
                    self.player.attack=None
                    self.inputs=InputState()
                    return
                target = self.room_index + 1
                if self.stage.category in ('save','shop') and self.retry_room is not None:
                    target, self.retry_room = self.retry_room, None
                from market_gate import Crossing,is_market
                if is_market(self.room_index) or is_market(target):
                    self.crossing = Crossing(target)
                    return
                self.gear.bank_drops(self.rewards)
                self.enter_room(target, self.player.hp, self.player.weapon,play_intro=True)


def run(frame_hook=None, startup_hook=None):
    """frame_hook은 실제 SDL 이벤트를 주입하는 실행 검증용이다."""
    p2d.open_canvas(WINDOW_WIDTH, WINDOW_HEIGHT, sync=True)
    try:
        if not p2d.window or not p2d.renderer:
            raise RuntimeError("SDL 창 또는 렌더러를 생성하지 못했습니다.")
        # 데스크톱 해상도에서 출력하고 HUD와 입력은 논리 좌표를 사용한다.
        if sdl2.SDL_SetWindowFullscreen(p2d.window, sdl2.SDL_WINDOW_FULLSCREEN_DESKTOP) != 0:
            raise RuntimeError("테두리 없는 전체화면 전환 실패: " + sdl2.SDL_GetError().decode(errors="replace"))
        fit_desktop()
        from startup_screen import wait_for_start
        sdl2.SDL_SetWindowTitle(p2d.window, WINDOW_TITLE.encode("utf-8"))
        if not wait_for_start(desktop_events,startup_hook):
            return 0
        from pathlib import Path
        game = MapGame(start_at_home=True,profile_path=Path(__file__).resolve().parent/"saves"/"chronicle.json")
        game.visuals = DemoSprites()
        # Discard gameplay inputs queued during loading, but honor exits.
        for event in desktop_events():
            if event.type == sdl2.SDL_QUIT or (event.type == sdl2.SDL_KEYDOWN
                    and event.key.keysym.sym == sdl2.SDLK_q):
                return 0
        previous = perf_counter()
        fps_elapsed = 0.0
        fps_frames = 0
        frames = 0
        while not game.inputs.quit_requested:
            start = perf_counter()
            raw_dt = max(0.0, start - previous)
            previous = start
            dt = min(raw_dt, MAX_DT)
            if frame_hook is not None:
                frame_hook(frames)
            game.inputs.collect(desktop_events())
            if game.inputs.quit_requested:
                break
            game.update(dt)
            game.draw()
            frames += 1
            fps_frames += 1
            fps_elapsed += raw_dt
            if fps_elapsed >= 0.25 or frames == 1:
                fps = fps_frames / fps_elapsed if fps_elapsed else 0.0
                title = (f"{WINDOW_TITLE} | {game.stage.region_at(game.player.x)} | {fps:.0f} FPS | Left/Right: move"
                         " | C: jump | Down+C: drop | Z: dash | X: attack | Space: switch | R: restart | Esc: pause | Q: quit"
                         f" | Weapon: {WEAPONS[game.player.weapon].name}"
                         f"{' (queued)' if game.player.switch_queued else ''}"
                         f" | Charges: {game.player.dash_charges}/2"
                         f" | Recharge: {game.player.recharge_remaining:.1f}s"
                         f" | Dummy HP: {game.dummy.hp}"
                         f" | Player HP: {game.player.hp}"
                         f" | Hazard hits: {game.player.hazard_hits}"
                         f" | Attack: {game.player.attack.data.name + ' ' + game.player.attack.phase if game.player.attack else 'Idle'}")
                if game.victory:
                    title = "JOHWAROK - VICTORY! Old Dokkaebi defeated | R: retry | Esc: pause | Q: quit"
                elif game.player.hp <= 0:
                    title = "JOHWAROK - YOU DIED | Press R to restart | Esc: pause | Q: quit"
                elif game.checkpoint.can_activate(game.player):
                    title = ("JOHWAROK - Checkpoint ACTIVE | R: respawn here" if game.checkpoint.active
                             else "JOHWAROK - Press UP to activate checkpoint | R: restart")
                elif game.at_boss_gate and not game.boss_active:
                    title = "JOHWAROK - Press UP to challenge Old Dokkaebi | R: restart"
                elif game.boss_active:
                    title = (f"JOHWAROK - Old Dokkaebi HP {game.boss.hp}/{game.boss.max_hp}"
                             f" | {game.boss.pattern}: {game.boss.state}"
                             f" | Player HP {game.player.hp} | X: attack | C: jump | Z: dash | Space: switch | R: retry")
                if isinstance(game, MapGame):
                    from map_route import ROOMS
                    title = (f"JOHWAROK / DEMO | {game.room_index + 1}/{len(ROOMS)} {game.stage.name}"
                             f" | HP {game.player.hp} | Revive {int(game.revive_available)}"
                             " | F: portal | R: new run | Esc: pause | Q: quit")
                if game.room_index < 0:
                    title = f"{WINDOW_TITLE} | {game.stage.name}"
                sdl2.SDL_SetWindowTitle(p2d.window, title.encode("utf-8"))
                fps_elapsed = 0.0
                fps_frames = 0
            remaining = 1.0 / TARGET_FPS - (perf_counter() - start)
            if remaining > 0:
                p2d.delay(remaining)
        return frames
    finally:
        if 'game' in locals():
            game.release_assets()
        p2d.close_canvas()
