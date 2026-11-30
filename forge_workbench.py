"""장터 상층 작업대. 게임 월드와 단련 화면이 같은 단야·모루를 그린다."""
from math import cos, sin
from pathlib import Path

from growth_settings import TEMPER_STAGES, TEMPER_ATTACK_BONUSES
from loadout_help import describe


ACTION = (220,124,530,178)
CLOSE = (471,568,544,608)
DURATION = .83
IMPACT = .32
# 원본 좌상단 기준 영역과 발 피벗. 망치를 옮겨도 발은 제자리에 남는다.
CELLS = {
    'idle': (121,59,449,485,293), 'raise': (607,30,922,485,766),
    'strike': (1070,113,1487,485,1227), 'ember': (44,604,497,931,269),
    'fire': (540,604,992,931,765), 'anvil': (1129,697,1438,931,1282)
}


def rows(forms):
    for i,form in enumerate(forms):
        top = 518-i*75
        yield form,(34,top-63,192,top)


def sprite(game,key,x,y,scale):
    from pico2d import pico2d as p
    if not hasattr(game.visuals,'smithy_atlas'):
        game.visuals.smithy_atlas=p.load_image(str(Path(__file__).parent/'Ui/Shop/danya_workshop.png'))
    atlas=game.visuals.smithy_atlas
    l,t,r,b,pivot=CELLS[key]
    w,h=(r-l)*scale,(b-t)*scale
    atlas.clip_draw(l,atlas.h-b,r-l,b-t,x+((r+l)/2-pivot)*scale,y+h/2,w,h)


def workshop(game,x,y,key):
    from pico2d import pico2d as p
    zoom=game.camera.zoom
    shop=game.shops[game.room_index]
    age=shop.strike_age if game.shop_menu=='forge' else DURATION
    if key=='smith':
        pose='idle' if age>=DURATION else 'raise' if age<IMPACT else 'strike'
        sprite(game,pose,x,y,.26*zoom)
        ax=x+56*zoom
        sprite(game,'anvil',ax,y,.12*zoom)
        if game.shop_menu=='forge':
            _,_,icon,_=describe('form:'+game.forge_preview)
            game.visuals.hud.asset(icon,ax,y+36*zoom,27*zoom,27*zoom)
        if IMPACT<=age<IMPACT+.33:
            t=(age-IMPACT)/.33
            for i in range(7):
                angle=.25+.43*i
                sx=ax+cos(angle)*(4+24*t)*zoom
                sy=y+(34+sin(angle)*26*t-12*t*t)*zoom
                p.draw_rectangle(sx-1,sy-1,sx+2,sy+2,255,192,95,filled=True)
    else:
        sprite(game,'fire' if age<DURATION else 'ember',x,y,.25*zoom)


def draw(game,hud,shop):
    from equipment_ui import frame
    from shop import temper_help
    wallet=game.rewards
    form=game.forge_preview
    level=wallet.temper_levels.get(form,0)
    striking=shop.strike_age<DURATION
    visible=level-1 if striking and shop.strike_age<IMPACT else level
    next_level=min(visible+1,len(TEMPER_STAGES)-1)
    name,_,icon,_=describe('form:'+form)
    copper=(206,153,102)
    frame((15,66,562,625),copper,(32,26,34))
    hud.text(38,590,'단야의 작업대',font=hud.title)
    hud.asset('scrap',324,590,28,28)
    hud.text(345,590,f'쇳조각 {wallet.scrap}')
    frame(CLOSE)
    hud.text(507,588,'닫기',centered=True)
    for candidate,rect in rows(game.gear.unlocked_forms):
        l,b,r,t=rect
        title,_,tile,_=describe('form:'+candidate)
        frame(rect,copper if candidate==form else (105,94,94))
        hud.asset(tile,l+22,b+32,34,34)
        hud.text(l+44,b+41,title,font=hud.small)
        rank=visible if candidate==form else wallet.temper_levels.get(candidate,0)
        hud.text(l+44,b+19,TEMPER_STAGES[rank],font=hud.small,color=copper)
    hud.asset(icon,258,482,68,68)
    hud.text(308,499,name,font=hud.title)
    stage=TEMPER_STAGES[visible]
    if next_level!=visible:
        stage+=' → '+TEMPER_STAGES[next_level]
    hud.text(309,462,stage,color=copper)
    hud.text(223,408,'평타·기술 피해',font=hud.small)
    hud.text(223,378,f'+{TEMPER_ATTACK_BONUSES[visible]:.0%} → +{TEMPER_ATTACK_BONUSES[next_level]:.0%}' if next_level!=visible else f'+{TEMPER_ATTACK_BONUSES[visible]:.0%}')
    for i,(slot,line) in enumerate(zip(('본체','A','S'),temper_help(form))):
        hud.text(222,332-i*38,slot+'  '+line,font=hud.small)
    frame(ACTION,copper if wallet.scrap and next_level!=visible else (115,104,103))
    label='단련 중' if striking else '최종 단련 완료' if visible==len(TEMPER_STAGES)-1 else '쇳조각 1개로 단련'
    hud.text(375,151,label,centered=True)
    if game.shop_message and not striking:
        hud.text(283,94,game.shop_message,centered=True,font=hud.small)

def draw_loft(game):
    from pico2d import pico2d as p
    if not hasattr(game.visuals,'forge_timber'):
        game.visuals.forge_timber=p.load_image(str(Path(__file__).parent/'Ui/Shop/forge_timber.png'))
    beam=game.visuals.forge_timber
    z=game.camera.zoom
    for slab in game.stage.platforms:
        for post in (slab.left+8,slab.right-12):
            x,y=game.camera.screen_point(post,(100+slab.bottom)/2)
            beam.composite_draw(1.5708,'',x,y,(slab.bottom-100)*z,9*z)
        width=slab.right-slab.left
        count=max(1,round(width/94))
        for i in range(count):
            x,y=game.camera.screen_point(slab.left+(i+.5)*width/count,(slab.top+slab.bottom)/2)
            beam.draw(x,y,width*z/count+1,(slab.top-slab.bottom)*z)
