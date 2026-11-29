"""쉼터 장터. 가격과 회복량은 밸런스 시험값이다."""
import random
from pathlib import Path

import sdl2
from equipment import ITEMS
from growth_settings import INSCRIPTION_THRESHOLD
from reward_system import heal
from reward_chest_ui import inside

ITEM_PRICE = 25
POTION_PRICE = 40
POTION_HP = 40
REROLL_BASE = 10
REROLL_STEP = 5
STALLS = {'potion': (340, '약방'), 'items': (655, '유물 좌판'), 'reroll': (940, '복륜')}
CLOSE = (928, 521, 1020, 565)


class Shop:
    def __init__(self):
        self.stock = random.sample(list(ITEMS), 3)
        self.sold = set()
        self.rolls = 0
        self.potion_sold = False

    @property
    def reroll_price(self):
        return REROLL_BASE + self.rolls * REROLL_STEP

    def trade(self, game, stall, index=0):
        wallet = game.rewards
        price = {'items': ITEM_PRICE, 'reroll': self.reroll_price, 'potion': POTION_PRICE}[stall]
        if stall == 'items' and index in self.sold or stall == 'potion' and self.potion_sold:
            return '이미 품절되었습니다'
        if stall == 'potion' and game.player.hp >= game.player.max_hp:
            return '체력이 가득 찼습니다'
        if wallet.gold < price:
            return '골드가 부족합니다'
        if stall == 'items':
            gear = game.gear
            drop = gear.add_drop(self.stock[index], game.player, 'shop')
            if None in gear.equipment.slots:
                gear.take(drop, game.player)
                result = '구매한 유물을 장착했습니다'
            else:
                result = '앞에 놓인 유물 · F 교체 / F 길게 골드 전환'
            self.sold.add(index)
        elif stall == 'potion':
            amount = heal(game.player, POTION_HP)
            self.potion_sold = True
            result = f'체력을 {amount:g} 회복했습니다'
        else:
            candidates = [key for key in ITEMS if key not in self.stock]
            self.stock = random.sample(candidates if len(candidates) >= 3 else list(ITEMS), 3)
            self.sold.clear()
            self.rolls += 1
            result = '유물 좌판에 새 상품이 들어왔습니다'
        wallet.gold -= price
        return result


def nearby(game):
    if game.stage.category in ('save', 'shop') and abs(game.player.y - 100) < 40:
        x = game.player.x + game.player.width / 2
        return next((key for key,(pos,_) in STALLS.items() if abs(x-pos) < 85), None)


def cards(stall):
    if stall == 'items':
        return [(245+i*272, 220, 490+i*272, 482) for i in range(3)]
    return [(440, 220, 840, 482)]


def update_menu(game):
    inputs = game.inputs
    if sdl2.SDLK_ESCAPE in inputs.pressed or any(inside(pt,CLOSE) for pt in inputs.clicks):
        game.shop_menu = None
        return
    for point in inputs.clicks:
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
    left,right = {'potion':(0,.306),'items':(.306,.704),'reroll':(.704,1)}[key]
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
    for key,(pos,name) in STALLS.items():
        x,y = game.camera.screen_point(pos,100)
        height = (165 if key=='items' else 128)*game.camera.zoom
        prop(game,key,x,y,height)
        if nearby(game)==key and not game.shop_menu and not game.life:
            game.visuals.hud.text(x,y+height+18,'F  '+name,'F  Shop',centered=True)


def item_effect(stats):
    return ' · '.join(text for value,text in (
        (stats.attack,f'공격력 +{stats.attack:.0%}'), (stats.hp,f'최대 체력 +{stats.hp}'),
        (stats.reduction,f'피해 감소 +{stats.reduction:.0%}'),
        (stats.stagger,f'강인도 피해 +{stats.stagger:.0%}')) if value)


def draw_menu(hud,game):
    from equipment_ui import frame
    from reward_icons import draw as draw_item
    stall = game.shop_menu
    shop = game.shops[game.room_index]
    frame((210,140,1070,585))
    hud.text(260,548,STALLS[stall][1],font=hud.title)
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
            engraving = f'{item.inscription} {count} → {count+1} / {INSCRIPTION_THRESHOLD}' if None in slots else f'{item.inscription} {count} · 교체 시 반영'
            if i in shop.sold:
                engraving = f'{item.inscription} {count} / {INSCRIPTION_THRESHOLD}'
            hud.text(x,297,engraving,centered=True)
            if key in slots:
                hud.text(x,272,'보유 중',centered=True,font=hud.small)
            cost = '품절' if i in shop.sold else f'구매  {ITEM_PRICE} 골드'
        else:
            prop(game,stall,x,349,103)
            potion = stall=='potion'
            hud.text(x,320,f'즉시 체력 {POTION_HP} 회복' if potion else '유물 세 칸을 새 상품으로 교체',centered=True)
            cost = ('품절' if shop.potion_sold else f'구매  {POTION_PRICE} 골드') if potion else f'다시 뽑기  {shop.reroll_price} 골드'
        hud.text(x,244,cost,centered=True,color=(238,196,117))
    hud.text(640,177,game.shop_message or '상품을 클릭해 거래합니다',centered=True)
