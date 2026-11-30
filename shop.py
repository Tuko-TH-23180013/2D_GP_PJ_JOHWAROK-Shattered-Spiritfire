"""쉼터 장터. 가격과 회복량은 밸런스 시험값이다."""
import random
from math import sin, pi
from pathlib import Path

import sdl2
from growth_settings import TEMPER_STAGES, TEMPER_ATTACK_BONUSES
from equipment import ITEMS
from equipment import next_threshold
from reward_system import heal
from reward_chest_ui import inside
import npc_idle

ITEM_PRICE = 25
MEALS = (('조죽', 20, 20), ('버섯장국', 40, 40), ('생선구이 한상', 65, 70))
REROLL_BASE = 10
REROLL_STEP = 5
DRAW_PRICE = 15
DRAW_LIMIT = 2
REVEAL_SECONDS = .65
STALLS = {'cook': (235, '요리사와 대화'), 'meal': (400, '식탁'),
          'items': (655, '유물 진열판'), 'merchant': (810, '상인과 대화'), 'draw': (980, '유물 뽑기')}
STALLS.update(smith=(465,'단야와 대화'), forge=(635,'방망이 화로'))

def stall_floor(key):
    return 238 if key in ('smith','forge') else 100
TEMPER_HELP = {
    'basic': ('연속 평타의 마지막 타격 강화', '귀무 난타의 마무리 강화', '완충 폭쇄 명중 강화'),
    'giant': ('지상 2타 내려찍기 강화', '찌르기가 더 멀리 닿음', '낙하 높이에 따라 착지 범위 확대'),
}

def temper_help(form):
    return TEMPER_HELP.get(form, ('평타 피해 증가', '기술 피해 증가', '기술 피해 증가'))

REFRESH = (475, 521, 674, 565)
VOICES = ('cook', 'merchant', 'smith')
CLOSE = (928, 521, 1020, 565)


class Shop:
    def __init__(self):
        self.stock = random.sample(list(ITEMS), 3)
        self.sold = set()
        self.rolls = 0
        self.draws = 0
        self.draw_key = None
        self.reveal_age = 0.0
        self.chat_turn = dict.fromkeys(VOICES,0)
        self.meal_sold = False

    @property
    def reroll_price(self):
        return REROLL_BASE + self.rolls * REROLL_STEP

    def trade(self, game, stall, index=0):
        wallet = game.rewards
        if stall == 'forge':
            form = getattr(game,"forge_preview",game.player.weapon)
            if form not in game.gear.unlocked_forms:
                return "해금한 방망이를 선택하세요"
            level = wallet.temper_levels.get(form,0)
            if level == len(TEMPER_STAGES)-1:
                return '최종 단련을 마쳤습니다'
            if wallet.scrap < 1:
                return '도깨비 쇳조각이 부족합니다'
            wallet.temper_levels[form] = level + 1
            wallet.scrap -= 1
            game.player.refresh_stats()
            return f'방망이 {TEMPER_STAGES[level+1]} 단련 완료'
        if stall == 'meal':
            name, price, recovery = MEALS[index]
        else:
            price = {'items': ITEM_PRICE, 'reroll': self.reroll_price, 'draw': DRAW_PRICE}[stall]
        if stall == 'draw' and self.draws >= DRAW_LIMIT:
            return '이곳의 뽑기 기회를 모두 사용했습니다'
        if stall == 'items' and index in self.sold or stall == 'meal' and self.meal_sold:
            return '이미 품절되었습니다'
        if stall == 'meal' and game.player.hp >= game.player.max_hp:
            return '체력이 가득 찼습니다'
        if wallet.gold < price:
            return '골드가 부족합니다'
        if stall in ('items','draw'):
            gear = game.gear
            key = self.stock[index] if stall=='items' else random.choice(tuple(ITEMS))
            drop = gear.add_drop(key, game.player, 'shop')
            gear.take(drop, game.player)
            game.shop_menu = None
            result = '유물을 장착했습니다' if drop.consumed else '교체할 칸을 선택하세요'
            if stall=='items':
                self.sold.add(index)
            else:
                self.draws += 1
                self.draw_key = key
                self.reveal_age = 0.0
                game.shop_menu = 'draw_result'
                result = ITEMS[key].name + ' · ' + result
        elif stall == 'meal':
            amount = heal(game.player, recovery)
            self.meal_sold = True
            result = f'{name} · 체력을 {amount:g} 회복했습니다'
        else:
            candidates = [key for key in ITEMS if key not in self.stock]
            self.stock = random.sample(candidates if len(candidates) >= 3 else list(ITEMS), 3)
            self.sold.clear()
            self.rolls += 1
            result = '유물 좌판에 새 상품이 들어왔습니다'
        wallet.gold -= price
        return result


def nearby(game):
    if game.stage.category in ('save', 'shop'):
        x = game.player.x + game.player.width / 2
        return next((key for key,(pos,_) in STALLS.items() if abs(x-pos) < 65 and abs(game.player.y-stall_floor(key)) < 40), None)


def cards(stall):
    if stall == 'forge':
        return [(484,220,796,275)]
    if stall in ('items','meal'):
        return [(245+i*272, 220, 490+i*272, 482) for i in range(3)]
    return [(440, 220, 840, 482)]


def update_menu(game,dt):
    inputs = game.inputs
    if game.shop_menu=='draw_result':
        shop = game.shops[game.room_index]
        shop.reveal_age += dt
        if shop.reveal_age >= REVEAL_SECONDS and (inputs.pressed & {sdl2.SDLK_ESCAPE,sdl2.SDLK_f}
                or any(inside(point,CLOSE) for point in inputs.clicks)):
            game.shop_menu = None
        return
    if game.shop_menu in VOICES:
        if inputs.pressed & {sdl2.SDLK_ESCAPE,sdl2.SDLK_f}:
            game.shop_menu = None
        return
    if sdl2.SDLK_ESCAPE in inputs.pressed or any(inside(pt,CLOSE) for pt in inputs.clicks):
        game.shop_menu = None
        return
    for point in inputs.clicks:
        if game.shop_menu=='items' and inside(point,REFRESH):
            game.shop_message = game.shops[game.room_index].trade(game,'reroll')
            return
        if game.shop_menu == 'forge' and inside(point,(790,410,987,452)):
            forms = game.gear.unlocked_forms
            current = getattr(game,'forge_preview',game.player.weapon)
            game.shop_message = ""
            game.forge_preview = forms[(forms.index(current)+1) % len(forms)]
            return
        for index,rect in enumerate(cards(game.shop_menu)):
            if inside(point, rect):
                game.shop_message = game.shops[game.room_index].trade(game,game.shop_menu,index)
                return


def stall_image(game):
    from pico2d import pico2d as p
    if not hasattr(game.visuals,'shop_stalls'):
        game.visuals.shop_stalls = p.load_image(str(Path(__file__).parent/'Ui'/'Shop'/'stalls.png'))
    return game.visuals.shop_stalls


def prop(game,key,x,y,height):
    image = stall_image(game)
    left,right = {'meal':(0,.31),'items':(.31,.69),'draw':(.69,1)}[key]
    start,end = round(image.w*left),round(image.w*right)
    image.clip_draw(start,0,end-start,image.h,x,y+height/2,height*(end-start)/image.h,height)


def draw_lining(game):
    from pico2d import pico2d as p
    if not hasattr(game.visuals,'shop_lining'):
        game.visuals.shop_lining = p.load_image(str(Path(__file__).parent/'Ui'/'Shop'/'lining.png'))
    image = game.visuals.shop_lining
    width = game.stage.width * game.camera.zoom
    height = max(920, width*image.h/image.w)
    x, floor = game.camera.screen_point(game.stage.width/2,100)
    image.draw(x, floor + height*(.5-.265), width, height)


def draw_stalls(game):
    from pico2d import pico2d as canvas
    for slab in game.stage.platforms:
        canvas.draw_rectangle(*game.camera.screen_rect(slab.left,slab.bottom,slab.right,slab.top),83,56,61,filled=True)
        canvas.draw_rectangle(*game.camera.screen_rect(slab.left,slab.top-3,slab.right,slab.top),182,137,91,filled=True)
    for key,(pos,name) in STALLS.items():
        x,y = game.camera.screen_point(pos,stall_floor(key))
        height = (165 if key=='items' else 128)*game.camera.zoom
        if key in ('smith','forge'):
            if not hasattr(game.visuals,'forge_images'):
                game.visuals.forge_images={k:canvas.load_image(str(Path(__file__).parent/'Ui'/'Shop'/(k+'.png'))) for k in ('smith','forge')}
            image=game.visuals.forge_images[key]
            height=78*game.camera.zoom
            if key=='smith':
                npc_idle.draw(game,key,image,(0,0,image.w,image.h),x,y,height*40/44,height)
            else:
                image.draw(x,y+height/2,height*40/44,height)
        elif key=='meal':
            food_sprite(game,0,x,y+height*.36,height*.9)
        elif key=='merchant':
            if not hasattr(game.visuals,'shop_merchant'):
                from pico2d import pico2d as p
                game.visuals.shop_merchant = p.load_image(str(Path(__file__).parent/'Ui'/'Shop'/'merchant.png'))
            merchant = game.visuals.shop_merchant
            h = 99 * game.camera.zoom
            npc_idle.draw(game,key,merchant,(0,0,merchant.w,merchant.h),x,y,h*merchant.w/merchant.h,h)
        elif key=='cook':
            image = stall_image(game)
            w = round(image.w*.31)
            npc_idle.draw(game,key,image,(0,0,w,image.h),x,y,height*w/image.h,height)
        else:
            prop(game,key,x,y,height)
        if key in VOICES:
            head = y + (h if key=='merchant' else height)
            npc_idle.labels(game,key,x,head,name if nearby(game)==key else None)
        elif nearby(game)==key and not game.shop_menu and not game.life:
            game.visuals.hud.interact(x,y+height+18,name,'Shop')


def item_effect(stats):
    return ' · '.join(text for value,text in (
        (stats.attack,f'공격력 +{stats.attack:.0%}'), (stats.hp,f'최대 체력 +{stats.hp}'),
        (stats.reduction,f'피해 감소 +{stats.reduction:.0%}'),
        (stats.stagger,f'강인도 피해 +{stats.stagger:.0%}')) if value)


def food_sprite(game,cell,x,y,size):
    if not hasattr(game.visuals,'shop_food'):
        from pico2d import pico2d as p
        game.visuals.shop_food = p.load_image(str(Path(__file__).parent/'Ui'/'Shop'/'food.png'))
    image = game.visuals.shop_food
    w,h = image.w//2,image.h//2
    image.clip_draw(cell%2*w,(1-cell//2)*h,w,h,x,y,size,size)


def draw_menu(hud,game):
    from equipment_ui import frame
    from reward_icons import draw as draw_item
    stall = game.shop_menu
    shop = game.shops[game.room_index]
    if stall=='draw_result':
        frame((340,175,1040,585))
        hud.text(690,543,'유물 보따리',centered=True,font=hud.title)
        t=min(1,shop.reveal_age/REVEAL_SECONDS)
        prop(game,'draw',690+10*sin(6*pi*t)*(1-t),246,100)
        draw_item(game.visuals.reward_items,shop.draw_key,690,316+142*t,18+74*t)
        if t>=1:
            item=ITEMS[shop.draw_key]
            hud.text(690,387,item.name,centered=True,font=hud.title)
            hud.text(690,354,item.inscription+' · '+item_effect(item.stats),centered=True)
            hud.text(690,210,'닫은 뒤 교체할 칸을 선택하세요' if game.gear.pending else '빈칸에 장착했습니다',centered=True)
            frame(CLOSE)
            hud.text(974,543,'닫기',centered=True)
        return
    if stall in VOICES:
        from npc_dialogue import speaker
        name = speaker(stall)
        frame((245,32,1035,150))
        hud.text(275,124,name)
        hud.text(275,83,game.shop_message)
        hud.interact(936,55,'닫기','Close')
        return
    frame((210,140,1070,585))
    if stall == 'forge':
        hud.text(265,542,'장터 화로 · 방망이 단련',font=hud.title)
        hud.text(690,542,f'쇳조각  {game.rewards.scrap}')
        frame(CLOSE)
        hud.text(974,543,'닫기',centered=True)
        from loadout_help import describe
        form = getattr(game,'forge_preview',game.player.weapon)
        name,_,icon,_ = describe('form:'+form)
        level = game.rewards.temper_levels.get(form,0)
        hud.asset(icon,345,405,86,86)
        hud.text(415,445,f'{name} · {TEMPER_STAGES[level]}',font=hud.title)
        hud.text(415,408,f'이 폼의 평타·기술 피해 +{TEMPER_ATTACK_BONUSES[level]:.0%}')
        frame((790,410,987,452))
        hud.text(888,431,'다른 방망이 선택',centered=True)
        for i,(slot,line) in enumerate(zip(('본체','A','S'),temper_help(form))):
            hud.text(415,368-i*31,f'{slot}   {line}',font=hud.small)
        frame(cards(stall)[0])
        label = '최종 단련 완료' if level == len(TEMPER_STAGES)-1 else f'{TEMPER_STAGES[level+1]} 단련 · 쇳조각 1개'
        hud.text(640,248,label,centered=True)
        hud.text(640,177,game.shop_message or '선택한 방망이의 평타·패시브·기술이 함께 강화됩니다',centered=True)
        return
    hud.text(260,548,STALLS[stall][1],font=hud.title)
    if stall=='items':
        frame(REFRESH)
        hud.text(575,543,f'새로고침  {shop.reroll_price} 골드',centered=True)
    hud.text(690,548,f'보유 골드  {game.rewards.gold}')
    frame(CLOSE)
    hud.text(974,543,'닫기','Close',centered=True)
    for i, rect in enumerate(cards(stall)):
        x = (rect[0]+rect[2])/2
        frame(rect, (236,192,120) if inside(game.inputs.mouse,rect) else (141,115,93))
        if stall=='items':
            key = shop.stock[i]
            item = ITEMS[key]
            draw_item(game.visuals.reward_items,key,x,423,60)
            count = game.gear.equipment.counts()[item.inscription]
            slots = game.gear.equipment.slots
            hud.text(x,362,item.name,centered=True)
            hud.text(x,327,item_effect(item.stats),centered=True)
            engraving = f'{item.inscription} {count} → {count+1} / {next_threshold(count)}' if None in slots else f'{item.inscription} {count} · 교체 시 반영'
            if i in shop.sold:
                engraving = f'{item.inscription} {count} / {next_threshold(count)}'
            hud.text(x,297,engraving,centered=True)
            if key in slots:
                hud.text(x,272,'보유 중',centered=True,font=hud.small)
            cost = '품절' if i in shop.sold else f'구매  {ITEM_PRICE} 골드'
        elif stall=='meal':
            name, price, recovery = MEALS[i]
            food_sprite(game,i+1,x,411,110)
            hud.text(x,324,name,centered=True)
            hud.text(x,291,f'체력 +{recovery}',centered=True)
            cost = '식사 완료' if shop.meal_sold else f'먹기  {price} 골드'
        else:
            prop(game,stall,x,349,103)
            hud.text(x,320,f'무작위 유물 하나 · 남은 기회 {DRAW_LIMIT-shop.draws}회',centered=True)
            cost = '기회 소진' if shop.draws>=DRAW_LIMIT else f'뽑기  {DRAW_PRICE} 골드'
        hud.text(x,244,cost,centered=True,color=(238,196,117))
    hint = '이 식탁에서는 세 음식 중 하나만 먹을 수 있습니다' if stall=='meal' else '상품을 클릭해 거래합니다'
    hud.text(775 if stall=="items" else 640,177,game.shop_message or hint,centered=True)
