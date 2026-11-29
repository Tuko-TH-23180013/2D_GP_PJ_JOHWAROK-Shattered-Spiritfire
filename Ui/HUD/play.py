"""Compact HUD with independent basic-form skills and equipped ability."""
from pico2d import pico2d as p2d
from .model import ratio, dash_levels

GOLD=(188,151,104)
CYAN=(100,225,237)
VIOLET=(170,133,214)
SHIFT_CENTER=(337,112)


def frame(rect,color=GOLD,fill=(15,18,29)):
    p2d.draw_rectangle(*rect,*fill,a=235,filled=True)
    p2d.draw_rectangle(*rect,*color)


def key(hud,label,x,y,width=30):
    frame((x-width/2,y-10,x+width/2,y+10))
    hud.text(x,y,label,centered=True,font=hud.small)


def player(hud,game):
    p=game.player
    frame((14,35,113,146))
    from motion_visual import ATLAS
    x,y,w,h=ATLAS['basic_motion']['frames'][0]['content']
    image=game.visuals.motion_images['basic']
    size=min(w,h*.65)
    image.clip_draw(int(x+(w-size)/2),int(image.h-y-size),int(size),int(size),64,91,92,92)
    frame((125,35,386,63),GOLD,fill=(38,20,35))
    hud.meter('meter_hp',130,49,251,18,ratio(p.hp,p.max_hp))
    hud.text(255,49,f'{p.hp} / {p.max_hp}',centered=True)
    for i,weapon in enumerate(('basic','giant')):
        x=418+i*40
        frame((x-17,35,x+17,69),CYAN if p.weapon==weapon else (81,77,90))
        hud.asset('weapon_basic' if weapon=='basic' else 'weapon_heavy',x,52,30,30)
    key(hud,'Space',438,18,52)
    if p.switch_queued:
        hud.text(438,83,'전환 예약','Queued',centered=True,font=hud.small,color=CYAN)
    key(hud,'Z',139,17,23)
    for i,level in enumerate(dash_levels(p)):
        x=175+i*30
        hud.asset('dash_empty',x,18,23,28)
        if level:
            image=hud.images['dash_ready']
            height=max(1,round(image.h*level))
            target=28*height/image.h
            image.clip_draw(0,0,image.w,height,x,4+target/2,23,target)


def skills(hud,game):
    from special_abilities import NAMES
    for label,x in (('A',162),('S',237)):
        frame((x-31,78,x+31,142),(107,94,88))
        hud.asset('weapon_basic' if game.player.weapon=='basic' else 'weapon_heavy',x,113,45,45)
        p2d.draw_rectangle(x-29,80,x+29,140,9,12,23,a=125,filled=True)
        key(hud,label,x,145,25)
        implemented = game.player.weapon == 'basic'
        if implemented:
            k=game.player.skills
            hud.asset('skill_slash' if label=='A' else 'skill_spirit',x,113,42,42)
            remaining = k.a_cooldown if label=='A' else k.s_recharge
            hud.text(x,88,'귀무난타' if label=='A' else '혼불 폭쇄',
                     'Flurry' if label=='A' else 'Rush',centered=True,font=hud.small,color=CYAN)
            if remaining > 0:
                if label=='A' or k.s_charges==0:
                    p2d.draw_rectangle(x-29,98,x+29,139,9,12,23,a=165,filled=True)
                hud.text(x,118,f'{remaining:.1f}',centered=True,font=hud.small)
            if label=='S':
                from combat_skill_settings import S_MAX_CHARGES
                hud.text(x,102,f'{k.s_charges}/{S_MAX_CHARGES}',centered=True,font=hud.small)
                if k.kind=='charge':
                    p2d.draw_rectangle(x-29,80,x-29+58*k.charge_ratio,83,*CYAN,filled=True)
        else:
            hud.text(x,88,'미구현','N/A',centered=True,font=hud.small,color=(175,165,155))
    abilities=game.abilities
    x,y=SHIFT_CENTER
    frame((x-32,78,x+32,142),VIOLET)
    key(hud,'Shift',x,145,50)
    name=abilities.equipped
    icon='skill_locked' if name is None else 'skill_slash' if name=='enlarge' else 'skill_spirit'
    hud.asset(icon,x,y,50,50)
    if name:
        remaining=abilities.cooldowns[name]
        if remaining>0:
            p2d.draw_rectangle(x-30,80,x+30,140,8,12,24,a=165,filled=True)
            hud.text(x,y,f'{remaining:.1f}',centered=True)
        elif not abilities.available(game.player,game.world,game.inputs.ability_direction):
            hud.text(x,y,'대기','Wait',centered=True,font=hud.small)
    if abilities.giant_remaining>0:
        import growth_settings as cfg
        fraction=ratio(abilities.giant_remaining,cfg.GIANT_DURATION)
        if name=='enlarge':
            p2d.draw_rectangle(x-28,80,x-28+56*fraction,83,*CYAN,filled=True)
        hud.text(125,176,f'거대화 {abilities.giant_remaining:.1f}s',f'Buff {abilities.giant_remaining:.1f}s',color=CYAN)


def currency(hud,game):
    from currency_visuals import draw_icon
    for kind,y,value in (('gold',86,game.rewards.gold),('jade',50,game.rewards.jade)):
        draw_icon(kind,1250,y,25)
        hud.text(1206,y,str(value),centered=True,font=hud.title)
    key(hud,'Tab',1206,16,38)
    hud.text(1235,16,'장비','Gear',font=hud.small,color=GOLD)


def draw(hud,game):
    import sdl2
    sdl2.SDL_SetRenderDrawBlendMode(p2d.renderer,sdl2.SDL_BLENDMODE_BLEND)
    player(hud,game)
    skills(hud,game)
    currency(hud,game)
