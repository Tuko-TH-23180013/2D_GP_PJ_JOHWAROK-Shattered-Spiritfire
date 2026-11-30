"""사용자 제공 데모 시트 렌더링. SDL 창이 열린 뒤 한 번 로드한다."""
from sprite_animation import ASSET_ROOT, CELL, HERO_SCALE, source_rect, draw_center


class DemoSprites:
    def __init__(self):
        from pico2d import pico2d as p2d
        self.hero = p2d.load_image(str(ASSET_ROOT / "hero.png"))
        self.background = p2d.load_image(str(ASSET_ROOT / "village.png"))
        self.dummy = p2d.load_image(str(ASSET_ROOT / "dummy.png"))
        self.font = p2d.load_font(str(ASSET_ROOT / "font.ttf"), 18)
        self.monster_images = {}
        from tree_visual import SHEET
        self.tree_sheet = p2d.load_image(str(SHEET))
        self.tree_collapse = p2d.load_image(str(SHEET.with_name("tree_collapse.png")))
        self.tree_fx = p2d.load_image(str(SHEET.with_name("tree_effects.png")))
        self.tree_rope = p2d.load_image(str(SHEET.with_name("tree_geumjul.png")))
        self.tree_sled = p2d.load_image(str(SHEET.with_name("mask_sled.png")))
        self.tree_arm = p2d.load_image(str(SHEET.with_name("tree_arm.png")))
        import json
        from hahoe_intro import ROOT as INTRO_ROOT, IntroAudio
        self.hahoe_intro_image=p2d.load_image(str(INTRO_ROOT/'intro.png'))
        self.hahoe_intro_atlas=json.loads((INTRO_ROOT/'atlas.json').read_text(encoding='utf-8'))
        self.intro_audio=IntroAudio()
        from hahoe_precinct import ROOT as PRECINCT_ROOT
        self.hahoe_gate=p2d.load_image(str(PRECINCT_ROOT/'thresholds.png'))
        self.granary_link=p2d.load_image(str(PRECINCT_ROOT/'granary_link.png'))
        import hahoe_fx
        self.hahoe_effects=p2d.load_image(str(hahoe_fx.ROOT/'effects.png'))
        import sdl2
        sdl2.SDL_SetTextureScaleMode(self.hahoe_gate.texture,sdl2.SDL_ScaleModeNearest)
        sdl2.SDL_SetTextureScaleMode(self.granary_link.texture,sdl2.SDL_ScaleModeNearest)
        sdl2.SDL_SetTextureScaleMode(self.hahoe_intro_image.texture,sdl2.SDL_ScaleModeNearest)
        sdl2.SDL_SetTextureScaleMode(self.hahoe_effects.texture,sdl2.SDL_ScaleModeNearest)
        trail_path = hahoe_fx.ROOT.parent.parent / 'normal' / 'attack_trails.png'
        self.normal_trails = p2d.load_image(str(trail_path))
        sdl2.SDL_SetTextureScaleMode(self.normal_trails.texture,sdl2.SDL_ScaleModeNearest)
        hahoe_fx.bind(self.hahoe_effects)
        import hahoe_charge_visual
        self.hahoe_charge=p2d.load_image(str(hahoe_charge_visual.ROOT/'charge.png'))
        sdl2.SDL_SetTextureScaleMode(self.hahoe_charge.texture,sdl2.SDL_ScaleModeNearest)
        eruption_path = hahoe_charge_visual.ROOT.parent / 'hahoe_spirit_v1' / 'eruption.png'
        self.hahoe_eruption = p2d.load_image(str(eruption_path))
        sdl2.SDL_SetTextureScaleMode(self.hahoe_eruption.texture,sdl2.SDL_ScaleModeNearest)
        hahoe_charge_visual.bind(self.hahoe_charge)
        # 보스 접근/첫 공격 중 디스크 로딩으로 프레임이 끊기지 않도록 미리 로드.
        from hahoe_visual import ROOT as HAHOE_ROOT, ATLAS as HAHOE_ATLAS, RIM_ROOT
        self.hahoe_rim=p2d.load_image(str(RIM_ROOT/'rim.png'))
        sdl2.SDL_SetTextureScaleMode(self.hahoe_rim.texture,sdl2.SDL_ScaleModeLinear)
        for name in HAHOE_ATLAS:
            self.monster_images['hahoe_detail_'+name]=p2d.load_image(str(HAHOE_ROOT/HAHOE_ATLAS[name].get('path',name+'.png')))
        from stage_portal import ASSET_ROOT as PORTAL_ROOT
        self.portal_image = p2d.load_image(str(PORTAL_ROOT/'portal_atlas.png'))
        self.altar_image = p2d.load_image(str(PORTAL_ROOT/'props.png'))
        self.chest_image = p2d.load_image(str(PORTAL_ROOT/'chests.png'))
        from reward_icons import ROOT as ITEM_ROOT
        self.reward_items = (p2d.load_image(str(ITEM_ROOT/'items.png')),
                             p2d.load_image(str(ITEM_ROOT.parent/'inscribed_relics.png')))
        from basic_combo_visual import ROOT
        self.basic_combo = p2d.load_image(str(ROOT / 'hero_basic_combo.png'))
        self.basic_fx = p2d.load_image(str(ROOT / 'basic_combo_fx.png'))
        from combat_skill_visual import ROOT as SKILL_ROOT
        self.skill_hero = p2d.load_image(str(SKILL_ROOT/'skills.png'))
        from giant_skill_visual import ROOT as GIANT_SKILL_ROOT
        self.giant_skill_hero=p2d.load_image(str(GIANT_SKILL_ROOT/'skills.png'))
        self.giant_skill_fx=p2d.load_image(str(GIANT_SKILL_ROOT/'effects.png'))
        import sdl2
        sdl2.SDL_SetTextureScaleMode(self.giant_skill_fx.texture,sdl2.SDL_ScaleModeLinear)
        self.rush_fx = p2d.load_image(str(SKILL_ROOT/'rush_fx.png'))
        from air_attack_visual import ROOT as AIR_ROOT
        self.air_hero = p2d.load_image(str(AIR_ROOT / 'hero_air.png'))
        from life_visual import ROOT as LIFE_ROOT
        self.life_images = {name:p2d.load_image(str(LIFE_ROOT/(name+'_life.png')))
                            for name in ('basic','giant')}
        from environment_visual import EnvironmentVisual
        self.environment = EnvironmentVisual()
        from giant_visual import ROOT as GIANT_ROOT
        self.giant_hero = p2d.load_image(str(GIANT_ROOT / 'hero_giant.png'))
        self.giant_fx = p2d.load_image(str(GIANT_ROOT / 'giant_fx.png'))
        from motion_visual import ROOT as MOTION_ROOT
        self.motion_images = {name:p2d.load_image(str(MOTION_ROOT / (name+'_motion.png')))
                              for name in ('basic','giant')}
        from motion_visual import RUN_ROOT
        self.run_images = {name:p2d.load_image(str(RUN_ROOT / (name+'_run.png')))
                           for name in ('basic','giant')}
        import sdl2
        sdl2.SDL_SetTextureScaleMode(self.portal_image.texture,sdl2.SDL_ScaleModeNearest)
        for asset in (self.altar_image,self.chest_image,*self.reward_items):
            sdl2.SDL_SetTextureScaleMode(asset.texture,sdl2.SDL_ScaleModeNearest)
        for asset in (self.giant_skill_hero,self.rush_fx,self.skill_hero,self.hero,self.basic_combo,self.basic_fx,self.air_hero,self.giant_hero,self.giant_fx,*self.motion_images.values(),*self.run_images.values(),*self.life_images.values()):
            sdl2.SDL_SetTextureScaleMode(asset.texture,sdl2.SDL_ScaleModeNearest)
        from Ui.HUD.renderer import HUD
        self.hud = HUD()
        if (self.hero.w, self.hero.h) != (800, 800):
            raise ValueError("데모 hero.png는 800×800 시트여야 합니다.")

    def draw_monster(self, monster, camera):
        from pico2d import pico2d as p2d
        from monster_sprites import CATALOG, pose
        import sdl2
        if monster.death_done:
            return
        if hasattr(monster,'phase_number'):
            from tree_visual import draw
            draw(self.tree_sheet,self.tree_arm,self.tree_sled,self.tree_rope,monster,camera,self.tree_collapse,self.tree_fx)
            return
        if monster.kind == 'hahoe':
            from hahoe_visual import draw
            draw(self,monster,camera)
            return
        from normal_monster_visual import ATLAS, ROOT, frame, source_rect, geometry, opacity
        if monster.kind in ATLAS:
            key = 'detail_'+monster.kind
            if key not in self.monster_images:
                self.monster_images[key] = p2d.load_image(str(ROOT / (monster.kind+'.png')))
                sdl2.SDL_SetTextureScaleMode(self.monster_images[key].texture,sdl2.SDL_ScaleModeNearest)
            image = self.monster_images[key]
            tint = (255,145,145) if monster.hit_flash > 0 else (255,255,255)
            sdl2.SDL_SetTextureColorMod(image.texture,*tint)
            image.opacify(opacity(monster))
            try:
                x,y,w,h = geometry(monster)
                facing = monster.attack.facing if monster.attack else monster.facing
                image.clip_composite_draw(*source_rect(monster.kind,frame(monster)),0,
                    'h' if facing < 0 else '',*camera.screen_point(x,y),w*camera.zoom,h*camera.zoom)
            finally:
                image.opacify(1)
                sdl2.SDL_SetTextureColorMod(image.texture,255,255,255)
            return
        sheet_id, frame = pose(monster)
        sheet = CATALOG[sheet_id]
        if sheet_id not in self.monster_images:
            self.monster_images[sheet_id] = p2d.load_image(str(sheet['file']))
        image = self.monster_images[sheet_id]
        cw, ch = sheet['frame_size']
        px, py = sheet['pico2d_pivot']
        # 원본 아트의 투명 여백 대신 실제 몸 높이로 배율을 통일한다.
        scale = monster.height / sheet['reference_body_height_px']
        facing = monster.attack.facing if monster.attack else monster.facing
        pivot_x = cw - px if facing < 0 else px
        anchor_y = monster.y + (monster.height / 2 if getattr(monster, 'flying', False) else 0)
        x = monster.x + monster.width / 2 + (cw / 2 - pivot_x) * scale
        y = anchor_y + (ch / 2 - py) * scale
        hurt = getattr(monster, 'hitstun_remaining', 0)
        angle = 0
        if hurt > 0:
            from math import sin
            from monsters import NORMAL_HITSTUN
            age = NORMAL_HITSTUN - hurt
            # 데모 회수 포즈에 짧은 반동/떨림을 더한다. 실제 충돌 위치는 유지한다.
            recoil = max(0, 1 - age / .20)
            x -= facing * 8 * recoil
            angle = facing * (.10 + .04 * sin(age * 55)) * min(1, hurt / .1)
        tint = (255, 140, 140) if monster.hit_flash > 0 else (255, 255, 255)
        sdl2.SDL_SetTextureColorMod(image.texture, *tint)
        x, y = camera.screen_point(x, y)
        try:
            image.clip_composite_draw(frame * cw, 0, cw, ch, angle,
                                      'h' if facing < 0 else '', x, y, cw * scale * camera.zoom, ch * scale * camera.zoom)
        finally:
            sdl2.SDL_SetTextureColorMod(image.texture, 255, 255, 255)

    def draw_attack_telegraph(self, actor, camera):
        from pico2d import pico2d as p2d
        from attack_telegraph import attack_telegraph, warning_pixels, Telegraph
        if getattr(actor,'kind','')=='hahoe':
            if actor.spirit.mode is not None:
                from hahoe_spirit_visual import draw
                draw(actor,camera,self.hahoe_eruption)
                return
            if actor.pattern=='SWEEP':
                from hahoe_sweep_visual import draw
                draw(actor,camera)
                return
            if actor.pattern=='DRAW':
                from hahoe_draw_visual import draw
                draw(actor,camera)
                return
            from hahoe_visual import draw_cut
            draw_cut(actor,camera)
        if hasattr(actor,'phase_number'):
            return
        cue = attack_telegraph(actor)
        from normal_monster_visual import ATLAS
        if getattr(actor,'kind','') in ATLAS:
            active = actor.attack is not None and actor.attack.phase == 'ACTIVE' and actor.hp > 0
            if active and actor.kind != 'ember':
                attack = actor.attack
                progress = (attack.elapsed - attack.data.startup) / attack.data.active
                self.draw_normal_trail(actor.kind, attack.bounds, attack.facing, progress, camera)
                return
            if cue is None:
                return
            color = (255,55,70) if active else (int(170+85*cue.progress),35,50)
            # 화면 기준 3px 네모: 줌이 달라도 예고가 굵은 상자로 변하지 않는다.
            for x,y in warning_pixels(cue):
                sx,sy = camera.screen_point(x,y)
                p2d.draw_rectangle(round(sx)-1,round(sy)-1,round(sx)+1,round(sy)+1,*color,filled=True)
            return
        if cue is None:
            return
        color = (255, 220, 60) if int(cue.progress * 8) % 2 == 0 else (255, 145, 40)
        b = cue.bounds
        # 경로 예상치이며 벽 정지/회피에 따라 실제 도달 위치는 달라진다.
        p2d.draw_rectangle(*camera.screen_rect(b.left, b.bottom, b.right, b.top), *color)
        sx, sy = cue.start
        ex, ey = cue.end
        dx, dy = ex - sx, ey - sy
        length = max(1, (dx * dx + dy * dy) ** .5)
        ux, uy = dx / length, dy / length
        for i in range(1, max(2, int(length / 14))):
            t = i / max(2, int(length / 14))
            x, y = sx + dx * t, sy + dy * t
            p2d.draw_rectangle(*camera.screen_rect(x - 2, y - 2, x + 2, y + 2), *color, filled=True)
        for side in (-1, 1):
            for i in range(8):
                x = ex - ux * i * 2 + side * uy * i
                y = ey - uy * i * 2 - side * ux * i
                p2d.draw_rectangle(*camera.screen_rect(x - 1, y - 1, x + 1, y + 1), *color, filled=True)
        x, y = camera.screen_point(actor.x + actor.width / 2, actor.y + actor.height + 40)
        self.font.draw(x - 4, y + 12, '!', color)
        p2d.draw_rectangle(x - 30, y - 8, x + 30, y - 3, 75, 65, 35, filled=True)
        p2d.draw_rectangle(x - 30, y - 8, x - 30 + 60 * cue.progress, y - 3, *color, filled=True)

    def draw_normal_trail(self, kind, bounds, facing, progress, camera):
        rows = ('jangseung', 'sotdae', 'mask', 'onggi', 'rice_chest', 'jige', 'ember')
        row = rows.index(kind)
        frame = max(0, min(3, int(progress * 4)))
        left, bottom, right, top = camera.screen_rect(bounds.left, bounds.bottom, bounds.right, bounds.top)
        self.normal_trails.clip_composite_draw(frame * 96, (6-row) * 64, 96, 64,
            0, 'h' if facing < 0 else '', (left+right)/2, (bottom+top)/2, right-left, top-bottom)

    def draw_background(self, camera):
        from pico2d import pico2d as p2d
        # 원본 배경의 데모 제목/조작 안내를 제외한 풍경 띠만 사용한다.
        p2d.draw_rectangle(0, 0, 1279, 719, 13, 22, 39, filled=True)
        width = 1280 * camera.zoom
        height = 212 * (1280 / 960) * camera.zoom
        offset = (camera.x * camera.zoom * 0.15) % width
        floor_y = camera.ground_screen_y - camera.y * camera.zoom * .15
        for index in range(int(1280 // width) + 2):
            left = index * width - offset
            self.background.clip_draw(0, 148, 960, 212, left + width / 2,
                                      floor_y + height / 2, width, height)
        self.background.clip_draw(700, 350, 200, 180, 1100, 550, 200, 180)

    def draw_dummy(self, dummy, camera):
        import sdl2
        if dummy.hp <= 0:
            return
        tint = (255, 140, 140) if dummy.hit_flash > 0 else (255, 255, 255)
        sdl2.SDL_SetTextureColorMod(self.dummy.texture, *tint)
        height = 65 if dummy.stagger_remaining > 0 else 90
        self.dummy.draw(*camera.screen_point(dummy.x + dummy.width / 2, dummy.y + height / 2),
                        90 * self.dummy.w / self.dummy.h * camera.zoom, height * camera.zoom)
        sdl2.SDL_SetTextureColorMod(self.dummy.texture, 255, 255, 255)

    def draw_labels(self, game):
        self.hud.draw(game)

    def draw_vitality_orbs(self, orbs, camera):
        """원기구슬 가칭: 교체 가능한 임시 녹색 픽셀 구슬과 회복 십자."""
        from pico2d import pico2d as p2d
        for orb in orbs:
            x, y = orb.x + 10, orb.y + 10
            for left, bottom, right, top, color in (
                (-7, -12, 7, 12, (26, 94, 66)),
                (-12, -7, 12, 7, (26, 94, 66)),
                (-6, -9, 6, 9, (85, 225, 145)),
                (-9, -6, 9, 6, (85, 225, 145)),
                (-2, -6, 2, 6, (235, 255, 215)),
                (-6, -2, 6, 2, (235, 255, 215)),
            ):
                p2d.draw_rectangle(*camera.screen_rect(x + left, y + bottom, x + right, y + top),
                                   *color, filled=True)

    def draw_dash_effect(self, player, animation, camera):
        import sdl2
        from pico2d import pico2d as p2d
        from dash_visual import COLORS
        from motion_visual import source_rect as motion_rect
        trail = animation.dash_trail
        for i,ghost in enumerate(trail.ghosts):
            image = self.motion_images[ghost.weapon]
            color = COLORS[ghost.weapon]
            alpha = trail.opacity(ghost)
            image.opacify(alpha)
            sdl2.SDL_SetTextureColorMod(image.texture,*color)
            try:
                x,y,w,h = ghost.rect
                image.clip_composite_draw(*motion_rect(ghost.weapon,5),0,
                    'h' if ghost.facing < 0 else '',*camera.screen_point(x,y),w*camera.zoom,h*camera.zoom)
            finally:
                image.opacify(1)
                sdl2.SDL_SetTextureColorMod(image.texture,255,255,255)
            if i+1 < len(trail.ghosts):
                nxt = trail.ghosts[i+1]
                if nxt.weapon != ghost.weapon or nxt.facing != ghost.facing or abs(nxt.center[1]-ghost.center[1]) > 1:
                    continue
                left,right = sorted((ghost.center[0],nxt.center[0]))
                # 실제 두 기록점 사이에만 궤적을 그린다. 벽 앞에서 더 뻗지 않는다.
                for offset in (-13,0,13):
                    y = ghost.center[1]+offset*ghost.scale
                    shade = tuple(int(v*(.3+alpha)) for v in color)
                    p2d.draw_rectangle(*camera.screen_rect(left,y,right,y+ghost.scale),*shade,filled=True)

    def draw_blink_ghosts(self,effects,camera):
        import sdl2
        from motion_visual import ATLAS, BODY_HEIGHT, source_rect
        for e in effects:
            if e.kind!='blink': continue
            t=e.age/e.lifetime
            image=self.motion_images[e.weapon]
            f=ATLAS[e.weapon+'_motion']['frames'][5]
            x,y,w,h=f['cell']
            px,py=f['foot'][0]-x,f['foot'][1]-y
            if e.facing<0: px=w-px
            scale=82/BODY_HEIGHT[e.weapon]*e.scale
            image.opacify(.55*(1-t)**2)
            sdl2.SDL_SetTextureColorMod(image.texture,110,235,255)
            try:
                cx=e.start[0]+(w/2-px)*scale
                cy=e.start[1]+(py-h/2)*scale
                image.clip_composite_draw(*source_rect(e.weapon,5),0,
                    'h' if e.facing<0 else '',*camera.screen_point(cx,cy),
                    w*scale*camera.zoom*(1-.65*t),h*scale*camera.zoom)
            finally:
                image.opacify(1)
                sdl2.SDL_SetTextureColorMod(image.texture,255,255,255)

    def draw_hero(self, player, animation, camera):
        from combat_skill_visual import draw as draw_skill
        if draw_skill(self,player,camera):
            return
        import sdl2
        from basic_combo_visual import detailed_attack, frame_index, hero_geometry, source_rect as detail_rect
        facing = (player.attack.facing if player.attack is not None else
                  player.dash_direction if player.dash_remaining > 1e-9 else player.facing)
        tint = (255, 120, 120) if player.hit_flash > 0 else (255, 255, 255)
        detailed = detailed_attack(player)
        giant = player.weapon == 'giant'
        import motion_visual as motion
        moving = motion.enabled(player)
        import air_attack_visual as air
        airborne = air.enabled(player)
        image = self.motion_images[player.weapon] if moving else self.air_hero if airborne else self.giant_hero if giant else self.basic_combo if detailed else self.hero
        if moving and motion.frame(player,animation) >= 9:
            image = self.run_images[player.weapon]
        sdl2.SDL_SetTextureColorMod(image.texture, *tint)
        image.opacify(0.65 if player.invulnerable else 1.0)
        try:
            if moving:
                x,y,w,h = motion.geometry(player,animation)
                image.clip_composite_draw(*motion.source_rect(player.weapon,motion.frame(player,animation)),0,
                    'h' if motion.facing(player) < 0 else '',*camera.screen_point(x,y),w*camera.zoom,h*camera.zoom)
            elif airborne:
                x,y,w,h = air.geometry(player)
                image.clip_composite_draw(*air.source_rect(air.frame(player.attack)),0,
                    'h' if facing < 0 else '',*camera.screen_point(x,y),w*camera.zoom,h*camera.zoom)
            elif giant:
                from giant_visual import geometry, frame, source_rect as giant_rect, hop
                from pico2d import pico2d as p2d
                if hop(player) > 0:
                    cx = player.x+player.width/2
                    p2d.draw_rectangle(*camera.screen_rect(cx-15,player.y,cx+15,player.y+2),35,28,35,filled=True)
                x,y,w,h = geometry(player,animation)
                image.clip_composite_draw(*giant_rect('hero_giant',frame(player,animation)),0,
                                          'h' if facing < 0 else '',*camera.screen_point(x,y),
                                          w*camera.zoom,h*camera.zoom)
            elif detailed:
                x,y,w,h = hero_geometry(player)
                image.clip_composite_draw(*detail_rect('hero_basic_combo',frame_index(player.attack)),0,
                                          'h' if facing < 0 else '',*camera.screen_point(x,y),
                                          w*camera.zoom,h*camera.zoom)
            else:
                image.clip_composite_draw(*source_rect(animation.frame), 0,
                                          'h' if facing < 0 else '',
                                          *camera.screen_point(*draw_center(player, 0)),
                                          CELL * HERO_SCALE * camera.zoom * player.body_scale,
                                          CELL * HERO_SCALE * camera.zoom * player.body_scale)
        finally:
            image.opacify(1.0)
            sdl2.SDL_SetTextureColorMod(image.texture, 255, 255, 255)

    def draw_giant_effect(self, player, camera, world):
        if player.weapon != 'giant' or player.skills.busy:
            return
        from giant_visual import effect, source_rect, ground_impact
        cue = effect(player)
        if cue is None:
            return
        index,opacity,b = cue
        contact = ground_impact(player,world)
        if index >= 3 and contact is None:
            index = 3  # 파편이 없는 공중 궤적
        self.giant_fx.opacify(opacity)
        try:
            bottom = max(b.bottom,contact[1]) if contact is not None else b.bottom
            self.giant_fx.clip_composite_draw(*source_rect('giant_fx',index,True),0,
                'h' if player.attack.facing < 0 else '',
                *camera.screen_point((b.left+b.right)/2,(bottom+b.top)/2),
                (b.right-b.left)*camera.zoom,(b.top-bottom)*camera.zoom)
            if contact is not None:
                x,y = contact
                height = 24*player.body_scale
                self.giant_fx.clip_draw(*source_rect('giant_fx',6+index%3,True),
                    *camera.screen_point(x,y+height/2),
                    (b.right-b.left)*camera.zoom,height*camera.zoom)
        finally:
            self.giant_fx.opacify(1)

    def draw_basic_effect(self, player, camera):
        if player.skills.busy:
            return
        from basic_combo_visual import effect, source_rect
        from pico2d import pico2d as p2d
        cue = effect(player)
        if cue is None:
            return
        b = cue.bounds
        self.basic_fx.opacify(cue.opacity)
        try:
            self.basic_fx.clip_composite_draw(*source_rect('basic_combo_fx',cue.frame,content=True),0,
                'h' if player.attack.facing < 0 else '',
                *camera.screen_point((b.left+b.right)/2,(b.bottom+b.top)/2),
                (b.right-b.left)*camera.zoom,(b.top-b.bottom)*camera.zoom)
        finally:
            self.basic_fx.opacify(1)
        # 명중 섬광은 공통 접촉 이벤트로 한 번만 표시한다(normal_attack_hits).
