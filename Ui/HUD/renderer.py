"""화면 고정형 데모 HUD. SDL 창 생성 이후 로드하며 게임 상태를 읽기만 한다."""
import ctypes
import os
from pathlib import Path

from pico2d import pico2d as p2d
import sdl2
from sdl2.sdlttf import TTF_SizeUTF8

from sprite_animation import ASSET_ROOT
from .model import ASSETS, ratio, dash_levels, boss_visible
from .location import ROOM_NAMES

PALE = (243, 228, 207)
GOLD = (181, 144, 92)
CYAN = (100, 222, 241)


class HUD:
    def __init__(self):
        self.images = {name: p2d.load_image(str(path)) for name, path in ASSETS.items()}
        for image in self.images.values():
            sdl2.SDL_SetTextureScaleMode(image.texture, sdl2.SDL_ScaleModeNearest)
        # 시스템 한글 폰트는 복제/배포하지 않는다. 없는 환경은 동봉 폰트/영문 사용.
        korean_font = Path(os.environ.get('WINDIR', '')) / 'Fonts' / 'malgun.ttf'
        self.korean = korean_font.is_file()
        font_path = korean_font if self.korean else ASSET_ROOT / 'font.ttf'
        self.font = p2d.load_font(str(font_path), 16)
        self.small = p2d.load_font(str(font_path), 12)
        self.title = p2d.load_font(str(font_path), 21)

    def text(self, x, y, ko, en=None, color=PALE, font=None, centered=False):
        value = ko if self.korean or en is None else en
        font = font or self.font
        if centered:
            width, height = ctypes.c_int(), ctypes.c_int()
            TTF_SizeUTF8(font.font, value.encode('utf-8'), ctypes.byref(width), ctypes.byref(height))
            x -= width.value / 2
        font.draw(round(x + 1), round(y - 1), value, (10, 12, 21))
        font.draw(round(x), round(y), value, color)

    def asset(self, name, x, y, w, h):
        self.images[name].draw(round(x), round(y), round(w), round(h))

    def meter(self, name, left, y, width, height, value):
        filled = round(width * max(0, min(1, value)))
        if filled:
            self.images[name].draw(left + filled / 2, y, filled, height)

    def draw_player(self, player):
        self.asset('player_panel', 220, 50, 422, 94)
        self.asset('portrait_dokkaebi', 58, 53, 84, 84)
        for index, weapon in enumerate(('basic', 'giant')):
            x = 141 + index * 62
            self.asset('slot_active' if player.weapon == weapon else 'slot_inactive', x, 76, 42, 42)
            self.asset('weapon_basic' if weapon == 'basic' else 'weapon_heavy', x, 76, 39, 39)
        self.text(172, 76, '↔', '<>', color=GOLD, centered=True)
        self.text(252, 81, '기본 방망이' if player.weapon == 'basic' else '거대 방망이',
                  'BASIC' if player.weapon == 'basic' else 'GIANT', font=self.small)
        self.text(252, 64, '전환 예약' if player.switch_queued else 'Space · 무기 전환',
                  'Switch queued' if player.switch_queued else 'Space: switch',
                  color=CYAN if player.switch_queued else GOLD, font=self.small)
        self.meter('meter_hp', 120, 40, 268, 9, ratio(player.hp, player.max_hp))
        self.asset('health_frame', 254, 40, 282, 22)
        self.text(254, 40, f'{player.hp} / {player.max_hp}', centered=True, font=self.small)
        for i, level in enumerate(dash_levels(player)):
            x = 130 + 34 * i
            self.asset('dash_empty', x, 16, 24, 28)
            if level > 0:
                image = self.images['dash_ready']
                source_h = max(1, round(image.h * level))
                dest_h = 28 * source_h / image.h
                image.clip_draw(0, 0, image.w, source_h, x, 2 + dest_h / 2, 24, dest_h)
        self.text(191, 16, f'대시 {player.dash_charges}/2', f'Dash {player.dash_charges}/2',
                  color=CYAN, font=self.small)

    def draw_abilities(self, game=None):
        self.asset('ability_panel', 624, 50, 150, 90)
        if game is not None and hasattr(game, 'abilities'):
            from special_abilities import NAMES
            abilities = game.abilities
            for name, x, icon in (('enlarge', 595, 'skill_slash'), ('blink', 653, 'skill_spirit')):
                selected = name == abilities.equipped
                self.asset('slot_active' if selected else 'slot_inactive', x, 49, 44, 44)
                self.asset(icon if name in abilities.owned else 'skill_locked', x, 49, 38, 38)
                self.text(x, 82, NAMES[name], name, centered=True, font=self.small)
                remaining = abilities.cooldowns[name]
                if remaining > 1e-9:
                    self.text(x, 49, f'{remaining:.1f}', centered=True, font=self.small)
            if abilities.giant_remaining > 1e-9:
                ko, en = f'거대화 {abilities.giant_remaining:.1f}s', f'Buff {abilities.giant_remaining:.1f}s'
            elif abilities.equipped:
                ready = abilities.available(game.player, game.world, game.inputs.ability_direction)
                ko, en = ('Shift 사용 가능', 'Shift ready') if ready else ('Shift 대기', 'Shift waiting')
            else:
                ko, en = '상자에서 획득', 'Find ability chest'
            self.text(624, 16, ko, en, centered=True, font=self.small, color=GOLD)
            return
        for key, x in (('A', 595), ('S', 653)):
            self.asset('slot_inactive', x, 49, 44, 44)
            self.asset('skill_locked', x, 49, 38, 38)
            self.text(x, 82, key, centered=True, font=self.small)
        self.text(624, 16, '능력 잠김', 'Abilities locked', centered=True, font=self.small, color=GOLD)

    def draw_boss(self, game):
        if not boss_visible(game):
            return
        boss = game.boss
        names = {'hahoe': ('하회탈 수호 무사', 'Hahoe guardian'),
                 'guardian': ('타락한 도깨비 수호신', 'Corrupted guardian')}
        ko, en = names.get(getattr(boss, 'kind', ''), ('오래된 도깨비', 'Old Dokkaebi'))
        self.asset('boss_panel', 640, 658, 650, 83)
        self.text(640, 704, ko, en, font=self.title, centered=True)
        self.meter('meter_boss', 346, 663, 586, 10, ratio(boss.hp, boss.max_hp))
        self.asset('boss_health_frame', 639, 661, 602, 23)
        self.text(640, 662, f'{boss.hp} / {boss.max_hp}', font=self.small, centered=True)
        self.meter('meter_stagger', 397, 632, 484, 5, ratio(boss.stagger, boss.stagger_limit or 0))
        self.asset('boss_stagger_frame', 639, 632, 500, 16)
        state = {'DOWN': ('다운', 'DOWN'), 'WAKE': ('기상', 'WAKE')}.get(boss.state, ('스태거', 'STAGGER'))
        self.text(640, 613, state[0], state[1], font=self.small, centered=True, color=GOLD)

    def draw_location(self, game):
        from map_route import ROOMS
        index = getattr(game, 'room_index', None)
        # 동봉 빈 재화 패널의 장식 테두리를 지역 표시에 재사용한다.
        self.asset('currency_panel', 1145, 674, 236, 76)
        self.text(1145, 692, '장승마을' + (f' · {index + 1}/{len(ROOMS)}' if index is not None else ''),
                  'Jangseung village' + (f' · {index + 1}/{len(ROOMS)}' if index is not None else ''),
                  centered=True, color=GOLD)
        name = ROOM_NAMES[index] if index is not None else '장승마을'
        self.text(1145, 664, name, game.stage.region_at(game.player.x), centered=True, font=self.small)
        if index is None:
            return
        count=0
        labels,english=[],[]
        for room in ROOMS:
            if room.category=='normal':
                count+=1
                ko=en=str(count)
            else:
                ko,en={'mid':('중','M'),'save':('쉼','S'),'main':('보','B')}[room.category]
            labels.append(ko)
            english.append(en)
        spacing=min(32,216/len(ROOMS))
        for i in range(len(ROOMS)):
            x = 1145+(i-(len(ROOMS)-1)/2)*spacing
            color = CYAN if i == index else GOLD if i in game.cleared_rooms else (75, 77, 90)
            p2d.draw_rectangle(x - spacing/2+2, 602, x + spacing/2-2, 626, *color)
            self.text(x, 614, labels[i], english[i], centered=True, font=self.small, color=color)
        if game.stage.category == 'save':
            ko, en = (('지역 부활 1회 · 포탈 F 이동', 'Revive x1 / F at portal') if game.revive_available
                      else ('부활 소진 · 포탈 F 재도전', 'Revive used / F to retry'))
        elif game.room_clear:
            ko, en = (('전투 완료', 'Battle complete') if game.victory else
                      ('출구 열림 · F 이동', 'Exit open / F to enter') if game.portal_open else
                      ('포탈 앞 보상을 모두 획득하세요', 'Collect all portal rewards'))
        else:
            alive = sum(e.hp > 0 for e in game.enemies) + int(game.boss is not None and game.boss.hp > 0)
            ko, en = (f'남은 적 {alive} · 포탈 F 이동', f'Enemies {alive} / F at portal') if game.portal_open else (f'남은 적 {alive} · 출구 잠김', f'Enemies {alive} / Exit locked')
        self.text(1145, 581, ko, en, centered=True, font=self.small, color=GOLD)
        if game.stage.category != 'save' and game.saved_room is not None:
            self.text(1145, 558, f'지역 부활 {int(game.revive_available)}회',
                      f'Revive: {int(game.revive_available)}', centered=True, font=self.small, color=CYAN)
        self.draw_stage_progress(game)

    def draw_stage_progress(self, game):
        flow = getattr(game, 'encounters', None)
        if flow is None or not flow.zones:
            return
        left, bottom, width, height = 30, 570, 210, 90
        def point(x,y):
            return left+width*x/game.stage.width,bottom+height*y/game.stage.height
        p2d.draw_rectangle(left,bottom,left+width,bottom+height,16,22,34,filled=True)
        for platform in game.stage.platforms:
            x,y = point(platform.left,platform.top)
            right,_ = point(platform.right,platform.top)
            p2d.draw_rectangle(x,y,right,y+1,110,135,145,filled=True)
        for enemy in game.enemies:
            if enemy.hp > 0:
                x,y = point(enemy.x+enemy.width/2,enemy.y+enemy.height/2)
                p2d.draw_rectangle(x-1,y-1,x+1,y+1,245,75,75,filled=True)
        portal = game.stage.boss_entrance
        x,y = point((portal.left+portal.right)/2,portal.bottom)
        color = CYAN if game.portal_open else (150,95,175)
        p2d.draw_rectangle(x-2,y-1,x+2,y+4,*color,filled=True)
        x,y = point(game.player.x+game.player.width/2,game.player.y)
        p2d.draw_rectangle(x-2,y-2,x+2,y+2,*PALE,filled=True)
        self.text(135, 550, f'전투 구역 {flow.completed}/{len(flow.zones)} 완료',
                  f'Areas cleared {flow.completed}/{len(flow.zones)}', centered=True, font=self.small, color=GOLD)

    def draw_notifications(self, game):
        life=getattr(game,'life',None)
        if life is not None and life.state!='dead':
            if life.state=='reviving':
                self.text(640,405,'혼불이 돌아옵니다','Spirit returning',centered=True,color=CYAN)
            return
        if game.victory:
            self.text(640, 380, '수호신 격파', 'VICTORY', centered=True, font=self.title, color=CYAN)
            self.text(640, 335, 'R 다시 도전 · Esc 종료', 'R retry / Esc quit', centered=True)
        elif game.player.hp <= 0:
            self.text(640, 405, '혼불이 꺼졌습니다', 'YOU DIED', centered=True, color=(255, 170, 180))
            self.text(640, 316, 'R 새 판 시작', 'R new run', centered=True, font=self.small)
        elif hasattr(game, 'room_index'):
            gate = game.stage.boss_entrance
            label_y=gate.bottom-24 if game.stage.category=='normal' else gate.top+24
            x, y = game.camera.screen_point((gate.left + gate.right) / 2, label_y)
            x = max(70, min(1210, x))
            if gate.right >= game.camera.x and gate.left <= game.camera.x + game.camera.visible_width:
                retry = game.stage.category == 'save' and game.retry_room is not None
                self.text(x, y, 'F 사망한 맵 재도전' if retry else 'F 다음 맵' if game.portal_open else '보상 획득 필요' if game.room_clear else '전투 완료 필요',
                          'F: retry failed room' if retry else 'F: next map' if game.portal_open else 'Collect rewards' if game.room_clear else 'Clear enemies', centered=True, color=GOLD)
        elif game.checkpoint.can_activate(game.player):
            self.text(640, 565, '체크포인트 활성' if game.checkpoint.active else '↑ 체크포인트 활성화',
                      'Checkpoint active' if game.checkpoint.active else 'UP: activate checkpoint', centered=True)
        elif game.at_boss_gate and not game.boss_active:
            self.text(640, 565, '↑ 보스 도전', 'UP: challenge boss', centered=True)

    def draw(self, game):
        p2d.draw_rectangle(0, 0, 1279, 99, 13, 15, 26, filled=True)
        p2d.draw_rectangle(0, 98, 1279, 99, 87, 73, 66, filled=True)
        self.draw_player(game.player)
        self.draw_abilities(game)
        self.draw_boss(game)
        self.draw_location(game)
        self.draw_notifications(game)
        if hasattr(game, 'rewards'):
            self.asset('currency_panel', 1190, 52, 160, 76)
            from currency_visuals import draw_icon
            for kind, y, ko, en, value in (('gold', 69, '골드', 'Gold', game.rewards.gold),
                                         ('jade', 36, '옥석', 'Jade', game.rewards.jade)):
                draw_icon(kind, 1129, y, 18)
                self.text(1145, y, ko, en, font=self.small, color=GOLD if kind == 'gold' else CYAN)
                self.text(1190, y, str(value), font=self.small)
        self.text(775, 71, '방향키 이동  C 점프  ↓+C 하강', 'Arrows move / C jump / Down+C drop', font=self.small)
        self.text(775, 50, 'X 공격  Z 대시  Space 무기 전환', 'X attack / Z dash / Space switch', font=self.small)
        self.text(775, 29, 'F 상호작용  Tab 장비  R 새 판  Esc 종료',
                  'F interact / Tab gear / R new run / Esc quit', color=GOLD, font=self.small)
        if hasattr(game, 'gear'):
            from equipment_ui import draw
            draw(self, game)
            from reward_chest_ui import draw as draw_chests
            draw_chests(self, game)
