"""Compact bronze gameplay HUD; combat skill slots are explicit placeholders."""
from math import sin
from pico2d import pico2d as p2d
from .model import ratio, dash_levels
from equipment_ui import frame

GOLD=(188,151,104)
CYAN=(100,225,237)
VIOLET=(170,133,214)
SHIFT_CENTER=(745,49)


def key(hud,label,x,y,width=30):
    p2d.draw_rectangle(x-width/2,y-9,x+width/2,y+9,15,18,30,filled=True)
    p2d.draw_rectangle(x-width/2,y-9,x+width/2,y+9,*GOLD)
    hud.text(x,y,label,centered=True,font=hud.small)


def player(hud,game):
    p=game.player
    frame((12,7,410,94))
    frame((20,14,91,87),GOLD)
    # Use the actual demo hero's upper body instead of the old placeholder portrait.
    from motion_visual import ATLAS
    data=ATLAS['basic_motion']['frames'][0]
    x,y,w,h=data['content']
    image=game.visuals.motion_images['basic']
    size=min(w,h*.65)
    image.clip_draw(int(x+(w-size)/2),int(image.h-y-size),int(size),int(size),56,51,64,64)
    for i,weapon in enumerate(('basic','giant')):
        x=116+i*57
        frame((x-17,60,x+17,94),CYAN if p.weapon==weapon else (81,77,90))
        hud.asset('weapon_basic' if weapon=='basic' else 'weapon_heavy',x,77,29,29)
    key(hud,'Space',220,77,50)
    hud.text(325,78,'기본 방망이' if p.weapon=='basic' else '거대 방망이',
             'Basic club' if p.weapon=='basic' else 'Giant club',centered=True,font=hud.small,color=GOLD)
    if p.switch_queued:
        hud.text(325,62,'전환 예약','Switch queued',centered=True,font=hud.small,color=CYAN)
    frame((102,31,397,54),GOLD,fill=(38,20,35))
    hud.meter('meter_hp',107,42,285,13,ratio(p.hp,p.max_hp))
    hud.text(250,42,f'{p.hp} / {p.max_hp}',centered=True,font=hud.small)
    key(hud,'Z',116,18,23)
    for i,level in enumerate(dash_levels(p)):
        x=146+i*26
        hud.asset('dash_empty',x,18,19,24)
        if level:
            image=hud.images['dash_ready']
            height=max(1,round(image.h*level))
            target=24*height/image.h
            image.clip_draw(0,0,image.w,height,x,6+target/2,19,target)
    hud.text(206,18,f'{p.dash_charges}/2',font=hud.small,color=CYAN)
    hud.text(386,18,'대시','Dash',centered=True,font=hud.small,color=GOLD)


def skills(hud,game):
    from special_abilities import NAMES
    hud.text(587,95,'방망이 스킬','Weapon skills',centered=True,font=hud.small,color=GOLD)
    for label,x in (('A',552),('S',622)):
        frame((x-28,21,x+28,77),(107,94,88))
        hud.asset('weapon_basic' if game.player.weapon=='basic' else 'weapon_heavy',x,50,35,35)
        p2d.draw_rectangle(x-25,24,x+25,74,9,12,23,a=130,filled=True)
        key(hud,label,x-17,79,22)
        hud.text(x,10,'준비 중','Not ready',centered=True,font=hud.small,color=(153,145,139))
    abilities=game.abilities
    x,y=SHIFT_CENTER
    frame((x-30,20,x+30,78),VIOLET)
    key(hud,'Shift',x,84,48)
    name=abilities.equipped
    icon='skill_locked' if name is None else 'skill_slash' if name=='enlarge' else 'skill_spirit'
    hud.asset(icon,x,y,44,44)
    if name:
        remaining=abilities.cooldowns[name]
        if remaining>0:
            p2d.draw_rectangle(x-27,23,x+27,75,8,12,24,a=165,filled=True)
            hud.text(x,y,f'{remaining:.1f}',centered=True)
        elif not abilities.available(game.player,game.world,game.inputs.ability_direction):
            hud.text(x,y,'대기','Wait',centered=True,font=hud.small)
        else:
            pulse=int(165+40*sin(game.elapsed*2))
            p2d.draw_rectangle(x-29,21,x+29,77,90,pulse,230)
    hud.text(x,10,NAMES[name] if name else '미장착',name or 'Empty',centered=True,font=hud.small,color=VIOLET)
    if abilities.giant_remaining>0:
        import growth_settings as cfg
        fraction=ratio(abilities.giant_remaining,cfg.GIANT_DURATION)
        if name=='enlarge':
            p2d.draw_rectangle(x-26,24,x-26+52*fraction,27,*CYAN,filled=True)
        hud.text(830,49,f'거대화 {abilities.giant_remaining:.1f}s',f'Buff {abilities.giant_remaining:.1f}s',font=hud.small,color=CYAN)


def currency(hud,game):
    from currency_visuals import draw_icon
    for kind,y,label,value in (('gold',75,'골드',game.rewards.gold),('jade',42,'옥석',game.rewards.jade)):
        color=GOLD if kind=='gold' else VIOLET
        frame((1110,y-13,1265,y+13),color)
        draw_icon(kind,1129,y,20)
        hud.text(1148,y,label,kind.title(),font=hud.small,color=color)
        hud.text(1222,y,str(value),centered=True)
    key(hud,'Tab',1140,12,36)
    hud.text(1170,12,'장비','Equipment',font=hud.small,color=GOLD)


def draw(hud,game):
    import sdl2
    sdl2.SDL_SetRenderDrawBlendMode(p2d.renderer,sdl2.SDL_BLENDMODE_BLEND)
    p2d.draw_rectangle(0,0,1279,99,8,11,22,a=215,filled=True)
    player(hud,game)
    skills(hud,game)
    currency(hud,game)
