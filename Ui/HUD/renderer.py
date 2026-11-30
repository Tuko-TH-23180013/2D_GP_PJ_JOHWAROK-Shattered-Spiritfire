"""화면 고정형 데모 HUD. SDL 창 생성 이후 로드하며 게임 상태를 읽기만 한다."""
from pico2d import pico2d as p2d
import sdl2

from .model import ASSETS, ratio, dash_levels, boss_visible
from .location import ROOM_NAMES

PALE = (243, 228, 207)
GOLD = (181, 144, 92)
CYAN = (100, 222, 241)


def play_time(seconds):
    minutes,seconds = divmod(int(seconds),60)
    hours,minutes = divmod(minutes,60)
    return f'{hours:02}:{minutes:02}:{seconds:02}'


class HUD:
    def __init__(self):
        self.images = {name: p2d.load_image(str(path)) for name, path in ASSETS.items()}
        for image in self.images.values():
            sdl2.SDL_SetTextureScaleMode(image.texture, sdl2.SDL_ScaleModeNearest)
        from skill_catalog import SKILLS
        from .icon_theme import TILES
        for name in {info.icon for info in SKILLS.values()} | {tile.atlas for tile in TILES.values()}:
            # 고해상도 아이콘을 45~78px로 줄일 때 세부 픽셀이 점 잡음이 되지 않게 한다.
            sdl2.SDL_SetTextureScaleMode(self.images[name].texture,sdl2.SDL_ScaleModeLinear)
        # 시스템 글꼴은 복제/배포하지 않는다. 모든 UI가 같은 렌더링 정책을 사용한다.
        from .typography import UIFont,font_source
        _,self.korean=font_source()
        self.font=UIFont(17)
        self.small=UIFont(14)
        self.title=UIFont(22)
        self.dialogue=UIFont(22)
        from .text_cache import TextCache
        self.text_cache=TextCache()

    def text(self, x, y, ko, en=None, color=PALE, font=None, centered=False, opacity=1.):
        value = ko if self.korean or en is None else en
        font = font or self.font
        self.text_cache.draw(font,value,x,y,color,centered,opacity)

    def interact(self,x,y,ko,en=None):
        from settings import WINDOW_WIDTH, WINDOW_HEIGHT
        label = ko if self.korean or en is None else en
        glyph = self.text_cache.get(self.font,label)
        width = round(glyph.w/self.font.raster_scale)+48
        left = max(4,min(WINDOW_WIDTH-width-4,round(x-width/2)))
        y = max(17,min(WINDOW_HEIGHT-17,round(y)))
        p2d.draw_rectangle(left,y-15,left+width,y+15,15,18,31,filled=True)
        p2d.draw_rectangle(left,y-15,left+width,y+15,*GOLD)
        p2d.draw_rectangle(left+4,y-11,left+28,y+11,69,53,44,filled=True)
        p2d.draw_rectangle(left+4,y-11,left+28,y+11,*GOLD)
        self.text(left+16,y,'F',centered=True,color=(255,231,175))
        self.text(left+35,y,label)

    def asset(self, name, x, y, w, h):
        from .icon_theme import draw as draw_themed_icon
        if draw_themed_icon(self,name,x,y,w,h):
            return
        self.images[name].draw(round(x), round(y), round(w), round(h))

    def meter(self, name, left, y, width, height, value):
        filled = round(width * max(0, min(1, value)))
        if filled:
            self.images[name].draw(left + filled / 2, y, filled, height)

    def draw_boss(self, game):
        if not boss_visible(game):
            return
        boss = game.boss
        names = {'hahoe': ('하회탈 수호 무사', 'Hahoe guardian'),
                 'guardian': ('타락한 도깨비 수호신', 'Corrupted guardian')}
        ko, en = names.get(getattr(boss, 'kind', ''), ('오래된 도깨비', 'Old Dokkaebi'))
        if hasattr(boss,'phase_number'):
            ko = f'장승 신수목 · {boss.phase_number}페이즈'
            en = f'Sacred Tree · Phase {boss.phase_number}'
        self.asset('boss_panel', 640, 658, 650, 83)
        self.text(640, 704, ko, en, font=self.title, centered=True)
        self.meter('meter_boss', 346, 663, 586, 10, ratio(boss.hp, boss.max_hp))
        self.asset('boss_health_frame', 639, 661, 602, 23)
        self.text(640, 662, f'{boss.hp} / {boss.max_hp}', font=self.small, centered=True)
        self.meter('meter_stagger', 397, 632, 484, 5, ratio(boss.stagger, boss.stagger_limit or 0))
        self.asset('boss_stagger_frame', 639, 632, 500, 16)
        state = {'DOWN': ('다운', 'DOWN'), 'WAKE': ('기상', 'WAKE')}.get(boss.state, ('스태거', 'STAGGER'))
        resist=getattr(boss,"stagger_resist_remaining",0)
        if resist>0:
            state=(f"강인도 보호 {resist:.1f}초",f"Stagger guard {resist:.1f}s")
        self.text(640, 613, state[0], state[1], font=self.small, centered=True, color=GOLD)
        if getattr(boss,'binding',0)>0:
            self.text(640,589,f'금줄 조이기 {boss.binding:.1f}초 · 강인도를 무너뜨리세요',f'Break its guard · {boss.binding:.1f}s' ,centered=True,color=GOLD)
        spirit=getattr(boss,'spirit',None)
        if spirit and spirit.mode=='CHARGE':
            self.text(640,589,f'혼기 축적 {spirit.remaining:.1f}초 · 공격해 강인도를 무너뜨리세요',
                      'Break the guard before the spirit gathers',font=self.small,centered=True,color=GOLD)
        elif spirit and spirit.mode=='BURST':
            self.text(640,589,'혼기 검무 · 무적 · 붉은 영역을 피하세요',
                      'Invulnerable dance - avoid the red area',font=self.small,centered=True,color=GOLD)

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
        if game.stage.category in ('save','shop'):
            ko, en = (('지역 부활 1회 · 포탈 F 이동', 'Revive x1 / F at portal') if game.revive_available
                      else ('부활 소진 · 포탈 F 재도전', 'Revive used / F to retry'))
        elif game.stage.category=='passage':
            ko,en=('문 앞에서 F · 하회탈 마당 입장','F at the great gate')
        elif game.room_clear:
            ko, en = (('전투 완료', 'Battle complete') if game.victory else
                      ('출구 열림 · F 이동', 'Exit open / F to enter') if game.portal_open else
                      ('포탈 앞 상자를 모두 여세요', 'Open all portal chests'))
        else:
            alive = sum(e.hp > 0 for e in game.enemies) + int(game.boss is not None and game.boss.hp > 0)
            ko, en = (f'남은 적 {alive} · 포탈 F 이동', f'Enemies {alive} / F at portal') if game.portal_open else (f'남은 적 {alive} · 출구 잠김', f'Enemies {alive} / Exit locked')
        self.text(1145, 614, ko, en, centered=True, font=self.small, color=GOLD)
        if game.stage.category not in ('save','shop') and game.saved_room is not None:
            self.text(1145, 591, f'지역 부활 {int(game.revive_available)}회',
                      f'Revive: {int(game.revive_available)}', centered=True, font=self.small, color=CYAN)
        self.draw_stage_progress(game)

    def draw_stage_progress(self, game):
        from .minimap import draw
        draw(self, game)

    def draw_notifications(self, game):
        life=getattr(game,'life',None)
        if life is not None and life.state!='dead':
            if life.state=='reviving':
                self.text(640,405,'혼불이 돌아옵니다','Spirit returning',centered=True,color=CYAN)
            return
        if game.victory:
            self.text(640, 380, '수호신 격파', 'VICTORY', centered=True, font=self.title, color=CYAN)
            if hasattr(game,'room_index'):
                self.text(640, 335, '옥석을 챙겨 감투로 돌아갑니다', 'Returning home with jade', centered=True)
            else:
                self.text(640, 335, 'R 다시 도전 · ESC 메뉴 · Q 종료', 'R retry / ESC menu / Q quit', centered=True)
        elif game.player.hp <= 0:
            self.text(640, 405, '혼불이 꺼졌습니다', 'YOU DIED', centered=True, color=(255, 170, 180))
            self.text(640, 316, 'R 새 판 시작', 'R new run', centered=True, font=self.small)
        elif hasattr(game, 'room_index'):
            if game.stage.category == 'main':
                return
            gate = game.stage.boss_entrance
            label_y=gate.bottom-24 if game.stage.category=='normal' else gate.top+24
            x, y = game.camera.screen_point((gate.left + gate.right) / 2, label_y)
            x = max(70, min(1210, x))
            if gate.right >= game.camera.x and gate.left <= game.camera.x + game.camera.visible_width:
                retry = game.stage.category in ('save','shop') and game.retry_room is not None
                if game.portal_open:
                    self.interact(x,y,'사망한 맵 재도전' if retry else '다음 맵',
                                  'Retry failed room' if retry else 'Next map')
                else:
                    self.text(x,y,'상자 열기 필요' if game.room_clear else '전투 완료 필요',
                              'Open chests' if game.room_clear else 'Clear enemies',centered=True,color=GOLD)
        elif game.checkpoint.can_activate(game.player):
            self.text(640, 565, '체크포인트 활성' if game.checkpoint.active else '↑ 체크포인트 활성화',
                      'Checkpoint active' if game.checkpoint.active else 'UP: activate checkpoint', centered=True)
        elif game.at_boss_gate and not game.boss_active:
            self.text(640, 565, '↑ 보스 도전', 'UP: challenge boss', centered=True)

    def draw(self, game):
        life = getattr(game,'life',None)
        if life and life.state == 'dead':
            from .death_report import draw
            draw(self,game,life.items,life.inscriptions,play_time(game.play_seconds))
            return
        if game.victory and hasattr(game, 'room_index'):
            from .death_report import draw
            from pause_menu import draw as draw_pause
            equipment = game.gear.equipment
            draw(self, game, tuple(filter(None, equipment.slots)), equipment.counts().items(),
                 play_time(game.play_seconds), victory=True)
            draw_pause(self, game)
            return
        if hasattr(game.boss,'phase_number') and game.boss.hp<=0 and not game.boss.death_done:
            from pause_menu import draw as draw_pause
            if 1.65 < game.boss.death_age < 3.15:
                from Ui.HUD.dialogue import draw as draw_dialogue
                age=game.boss.death_age
                draw_dialogue(self,'도깨비불','저 너머에도… 아직 불씨가 있다.',
                              speaker_en='Spiritfire',line_en='Beyond here... another ember lives.',
                              opacity=min(1,(age-1.65)/.2,(3.15-age)/.2))
            draw_pause(self,game)
            return
        if getattr(game.boss,'scene',None) in ('entrance','fusion'):
            from sacred_tree import ENTRANCE_SECONDS, REVEAL_TIME, FUSION_SECONDS
            from pico2d import pico2d as canvas
            from pause_menu import draw as draw_pause
            age=game.boss.scene_time
            entering=game.boss.scene=='entrance'
            duration=ENTRANCE_SECONDS if entering else FUSION_SECONDS
            bar=round(54*max(0,min(1,age/.4,(duration-age)/.45)))
            if bar:
                canvas.draw_rectangle(0,720-bar,1280,720,4,7,14,filled=True)
                canvas.draw_rectangle(0,0,1280,bar,4,7,14,filled=True)
            if not entering:
                self.draw_boss(game)
            if entering and REVEAL_TIME+.65 < age < ENTRANCE_SECONDS-.35:
                self.text(640,545,'잠식된 신수목','The Corrupted Guardian Tree',centered=True,font=self.title)
            draw_pause(self,game)
            return
        if getattr(game,'intro',None) is not None:
            from hahoe_intro import draw_overlay
            from pause_menu import draw as draw_pause
            draw_overlay(self,game)
            draw_pause(self,game)
            return
        from .play import draw as draw_play
        draw_play(self, game)
        if hasattr(game,'play_seconds') and game.room_index >= 0:
            from .play import frame
            frame((16,671,211,706))
            self.text(29,689,'플레이 시간','Play time',font=self.small,color=GOLD)
            self.text(158,689,play_time(game.play_seconds),centered=True)
        self.draw_boss(game)
        self.draw_location(game)
        self.draw_notifications(game)
        if getattr(game,'shop_menu',None):
            from shop import draw_menu
            draw_menu(self,game)
            return
        if hasattr(game, 'gear'):
            from equipment_ui import draw
            if not game.gear.presentation.taking:
                draw(self, game)
            from reward_chest_ui import draw as draw_chests
            draw_chests(self, game)
        from pause_menu import draw as draw_pause
        draw_pause(self,game)
