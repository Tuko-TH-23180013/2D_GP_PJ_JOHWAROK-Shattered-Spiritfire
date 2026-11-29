"""임시 상자와 마우스 보상 선택창. 아이콘은 기존 데모 리소스를 재사용한다."""
from equipment import ITEMS, BONUSES
from special_abilities import NAMES
import growth_settings as cfg


def cards(chest):
    count = len(chest.choices)
    return [(i, (540+i*270 if count > 1 else 560, 420,
                 780+i*270 if count > 1 else 1010, 510)) for i in range(count)]


def inside(point, rect):
    x, y = point
    l, b, r, t = rect
    return l <= x <= r and b <= y <= t


CLOSE = (920, 555, 1020, 595)
CONFIRM = (525, 185, 755, 230)


def handle_clicks(game):
    chest = game.gear.chest_open
    for point in game.inputs.clicks:
        if inside(point, CLOSE):
            game.gear.chest_open = None
            game.gear.reset_hold()
            return
        if inside(point, CONFIRM):
            if chest.claim(game):
                rect=cards(chest)[chest.selected][1]
                game.gear.presentation.take(chest,game,((rect[0]+rect[2])/2,465))
                return
        for index, rect in cards(chest):
            if inside(point, rect):
                chest.selected = index


def details(chest, index):
    key = chest.choices[index]
    if chest.kind == 'item':
        item = ITEMS[key]
        s, bonus = item.stats, BONUSES[item.inscription]
        return [
            (item.name, key),
            (f'자체 효과: 공격 +{s.attack:.0%} / 최대 HP +{s.hp} / 피해 감소 {s.reduction:.0%} / 스태거 +{s.stagger:.0%}',
             f'ATK +{s.attack:.0%} / Max HP +{s.hp} / DR {s.reduction:.0%} / Stagger +{s.stagger:.0%}'),
            (f'각인 {item.inscription} · {cfg.INSCRIPTION_THRESHOLD}개: 체력 +{bonus.hp}, 공격 +{bonus.attack:.0%}, 피해 감소 {bonus.reduction:.0%}, 스태거 +{bonus.stagger:.0%}',
             f'Set {cfg.INSCRIPTION_THRESHOLD}: ATK +{bonus.attack:.0%} / DR {bonus.reduction:.0%} / Stagger +{bonus.stagger:.0%}'),
            ('장비창에서 장착 · 바닥에서 F 길게 눌러 골드 전환',
             'Equip in inventory. Hold F on a dropped item to convert it.'),
        ]
    if key == 'enlarge':
        return [('거대화 · Shift', 'Enlarge / Shift'),
                (f'{cfg.GIANT_DURATION:g}초 지속 · 재사용 {cfg.GIANT_COOLDOWN:g}초 · 크기 {cfg.GIANT_SCALE:g}배',
                 f'Duration {cfg.GIANT_DURATION:g}s / Cooldown {cfg.GIANT_COOLDOWN:g}s / Size x{cfg.GIANT_SCALE:g}'),
                (f'피해 +{cfg.GIANT_DAMAGE:.0%}, 피해 감소 +{cfg.GIANT_REDUCTION:.0%} · 이동/대시 {cfg.GIANT_MOVE:.0%}/{cfg.GIANT_DASH:.0%}',
                 f'Damage +{cfg.GIANT_DAMAGE:.0%}, DR +{cfg.GIANT_REDUCTION:.0%}, move/dash {cfg.GIANT_MOVE:.0%}/{cfg.GIANT_DASH:.0%}'),
                ('공격·피격 범위 확대 / 지속 중 전투 가능', 'Larger attack/hurt boxes; combat allowed during buff')]
    return [('축지 · 방향키 + Shift', 'Blink / arrows + Shift'),
            (f'8방향 {cfg.BLINK_DISTANCE:g}px · 재사용 {cfg.BLINK_COOLDOWN:g}초',
             f'8 directions / {cfg.BLINK_DISTANCE:g}px / Cooldown {cfg.BLINK_COOLDOWN:g}s'),
            ('벽·천장·결계를 넘지 않음 / 무입력 시 바라보는 방향', 'Stops at walls/ceilings/barriers; no arrows: facing direction'),
            ('추가 무적 없음 · 공격/대시/폼 전환 중 발동 불가', 'No added invulnerability; blocked during attack/dash/form switch')]


def draw(hud, game):
    from pico2d import pico2d as p2d
    gear = game.gear
    cue=gear.presentation
    if not gear.open:
        nearby = gear.nearest_chest(game.player)
        if nearby and gear.chest_open is None:
            x,y = game.camera.screen_point(nearby.x+6,nearby.y+(94 if nearby.kind=='ability' else 70))
            hud.text(max(130,min(1150,x)),y, 'F 혼법함 · 능력 선택' if nearby.kind == 'ability' else 'F 청동 장비함 · 아이템',
                     'F ability chest' if nearby.kind == 'ability' else 'F item chest', centered=True, font=hud.small)
    chest = gear.chest_open
    if cue.taking:
        draw_take(hud,game,cue)
        return
    if chest is None:
        return
    accent=draw_frame(chest,cue.opening)
    hud.text(175,580,'혼법함 · 잠든 혼의 힘' if chest.kind=='ability' else '청동 장비함 · 봉인된 유산',
             'Spirit reliquary' if chest.kind=='ability' else 'Bronze equipment chest',font=hud.title)
    hud.text(175,540,'상자 안의 보상을 선택해 가져오세요 · 게임 일시정지','Choose a treasure inside / PAUSED',font=hud.small)
    draw_opening(hud,game,chest,cue.opening)
    preview = chest.selected
    for i,rect in cards(chest):
        hover = inside(game.inputs.mouse,rect)
        if hover:
            preview = i
        p2d.draw_rectangle(*rect, *((155,240,235) if hover or chest.selected == i else accent))
        x,y = (rect[0]+rect[2])/2,465
        key = chest.choices[i]
        progress=cue.opening
        ease=1-(1-progress)**3
        icon_x=310+(x-80-310)*ease
        icon_y=345+(y-345)*ease
        draw_icon(hud,game,chest.kind,key,icon_x,icon_y,42)
        hud.text(x-45,y,NAMES[key] if chest.kind == 'ability' else ITEMS[key].name,key,font=hud.small)
    if preview is None and len(chest.choices) == 1:
        preview = 0
    if preview is not None:
        import textwrap
        line_y=385
        for ko,en in details(chest,preview):
            lines=textwrap.wrap(ko if hud.korean else en,width=40 if hud.korean else 72)
            for line in lines:
                hud.text(540,line_y,line,line,font=hud.small)
                line_y-=22
    for rect,ko,en in ((CLOSE,'닫기','Close'),(CONFIRM,'선택 보상 획득' if chest.selected is not None else '먼저 보상을 선택하세요',
                                             'Claim selected reward' if chest.selected is not None else 'Select a reward first')):
        p2d.draw_rectangle(*rect,*accent)
        hud.text((rect[0]+rect[2])/2,(rect[1]+rect[3])/2,ko,en,centered=True,font=hud.small)


def icon_for(kind,key):
    return ('skill_slash' if key=='enlarge' else 'skill_spirit') if kind=='ability' else 'slot_active'

def draw_icon(hud,game,kind,key,x,y,size):
    if kind=='ability':hud.asset(icon_for(kind,key),x,y,size,size)
    else:
        from reward_icons import draw
        draw(game.visuals.reward_items,key,x,y,size)


class ScreenSpace:
    zoom=1
    def screen_point(self,x,y):return x,y


def draw_frame(chest,progress):
    from pico2d import pico2d as p2d
    from math import sin,cos,pi
    spirit=chest.kind=='ability'
    accent=(95,197,202) if spirit else (187,141,73)
    fill=(19,21,36) if spirit else (35,25,24)
    p2d.draw_rectangle(128,148,1132,627,9,11,18,filled=True)
    p2d.draw_rectangle(135,155,1125,620,*fill,filled=True)
    for inset in (0,5,12):
        p2d.draw_rectangle(135+inset,155+inset,1125-inset,620-inset,*accent)
    p2d.draw_rectangle(160,521,1100,524,*accent,filled=True)
    p2d.draw_rectangle(490,180,493,510,*accent,filled=True)
    for x in (151,1109):
        for y in (171,604):
            p2d.draw_rectangle(x-8,y-8,x+8,y+8,*accent,filled=True)
            p2d.draw_rectangle(x-3,y-3,x+3,y+3,*fill,filled=True)
    if spirit:
        for i in range(40):
            angle=i*pi/20
            x=315+cos(angle)*135
            y=365+sin(angle)*130
            color=(int(95+70*progress),95,int(145+60*progress))
            p2d.draw_rectangle(x-2,y-4,x+2,y+4,*color,filled=True)
        for y in (190,505):
            for x in range(190,461,30):
                p2d.draw_rectangle(x,y,x+10,y+3,*accent,filled=True)
    else:
        for y in range(240,511,45):
            p2d.draw_rectangle(175,y,465,y+2,65,44,30,filled=True)
        for x in (181,459):
            p2d.draw_rectangle(x-4,235,x+4,500,*accent,filled=True)
            for y in range(250,501,50):
                p2d.draw_rectangle(x-2,y-2,x+2,y+2,240,194,105,filled=True)
    return accent


def draw_opening(hud,game,chest,progress):
    from stage_portal import draw_asset,ATLAS
    image=game.visuals.chest_image
    base=2 if chest.kind=='ability' else 0
    scale=(125 if base else 235)/ATLAS['chests']['frames'][base][2]
    try:
        for index,alpha in ((base,1),(base+1,progress)):
            w,h=ATLAS['chests']['frames'][index][2:]
            image.opacify(alpha)
            draw_asset(image,'chests',index,ScreenSpace(),315,245,width=w*scale,height=h*scale)
    finally:image.opacify(1)
    hud.text(315,210,'혼법함' if base else '청동 장비함','Ability reliquary' if base else 'Equipment chest',centered=True)


def draw_take(hud,game,cue):
    from reward_presentation import TAKE_SECONDS
    from pico2d import pico2d as p2d
    from math import sin,pi
    t=min(1,cue.take_age/TAKE_SECONDS)
    for trail in range(6,-1,-1):
        u=max(0,t-trail*.025)
        ease=u*u*(3-2*u)
        x=cue.start[0]+(cue.target[0]-cue.start[0])*ease
        y=cue.start[1]+(cue.target[1]-cue.start[1])*ease+sin(u*pi)*65
        if trail:p2d.draw_rectangle(x-2,y-2,x+2,y+2,85,160,185,filled=True)
        else:draw_icon(hud,game,cue.chest.kind,cue.key,x,y,44-16*t)
    p2d.draw_rectangle(360,550,920,593,18,22,36,filled=True)
    hud.text(640,570,*cue.message,centered=True)
