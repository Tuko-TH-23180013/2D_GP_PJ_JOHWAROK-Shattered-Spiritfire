"""Compact HUD with independent basic-form skills and equipped ability."""
from pico2d import pico2d as p2d
from settings import SWITCH_COOLDOWN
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
    frame((14,35,113,146),CYAN if p.weapon=='basic' else GOLD)
    hud.asset('portrait_'+p.weapon,64,91,92,92)
    frame((125,35,386,63),GOLD,fill=(38,20,35))
    hud.meter('meter_hp',130,49,251,18,ratio(p.hp,p.max_hp))
    hud.text(255,49,f'{p.hp} / {p.max_hp}',centered=True)
    for i,weapon in enumerate(p.equipped_forms):
        x=418+i*40
        frame((x-17,35,x+17,69),CYAN if p.weapon==weapon else (81,77,90))
        hud.asset('weapon_basic' if weapon=='basic' else 'weapon_heavy',x,52,30,30)
        if weapon in p.techniques:
            p2d.draw_rectangle(x+9,60,x+14,65,*GOLD,filled=True)
    key(hud,'Space',438,18,52)
    if p.switch_cooldown > 1e-9:
        ready = 1-ratio(p.switch_cooldown,SWITCH_COOLDOWN)
        frame((400,72,476,79),GOLD)
        width = round(72*ready)
        if width:
            p2d.draw_rectangle(402,74,402+width,77,*CYAN,filled=True)
        hud.text(438,92,f'{p.switch_cooldown:.1f}s',centered=True,font=hud.small)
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
    from .cooldown import draw as draw_cooldown
    from skill_catalog import get_skill,state
    from .skill_icons import draw as draw_skill_icon
    for label,x in (('A',162),('S',237)):
        frame((x-31,78,x+31,142),(107,94,88))
        hud.asset('weapon_basic' if game.player.weapon=='basic' else 'weapon_heavy',x,113,45,45)
        p2d.draw_rectangle(x-29,80,x+29,140,9,12,23,a=125,filled=True)
        key(hud,label,x,145,25)
        info=get_skill(game.player.weapon,label)
        if info:
            draw_skill_icon(hud,info,x,116,48)
            remaining,charges,progress=state(game.player,info)
            if remaining > 0:
                draw_cooldown(hud,x,116,48,remaining,info.cooldown_seconds(),
                              usable=charges is not None and charges>0)
            if charges is not None:
                hud.text(x,88,f'{charges}/{info.max_charges()}',centered=True,font=hud.small,color=CYAN)
            if progress is not None:
                p2d.draw_rectangle(x-29,80,x-29+58*progress,83,*CYAN,filled=True)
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
            import growth_settings as cfg
            total=cfg.GIANT_COOLDOWN if name=='enlarge' else cfg.BLINK_COOLDOWN
            draw_cooldown(hud,x,y,50,remaining,total)
        elif not abilities.available(game.player,game.world,game.inputs.ability_direction):
            hud.text(x,y,'대기','Wait',centered=True,font=hud.small)
    if abilities.giant_remaining>0:
        import growth_settings as cfg
        fraction=ratio(abilities.giant_remaining,cfg.GIANT_DURATION)
        if name=='enlarge':
            p2d.draw_rectangle(x-28,80,x-28+56*fraction,83,*CYAN,filled=True)
        hud.text(125,176,f'거대화 {abilities.giant_remaining:.1f}s',f'Buff {abilities.giant_remaining:.1f}s',color=CYAN)


def currency_row(hud,rewards,kind):
    from currency_visuals import draw_icon
    y = {'jade':50,'gold':86,'scrap':122}[kind]
    value = getattr(rewards,kind)
    gain,left=rewards.gains.get(kind,(0,0))
    if left:
        rise=1-left/.85
        color=(247,203,108) if kind=='gold' else (171,230,209)
        hud.text(1149,y+round(13*rise),f'+{gain}',centered=True,font=hud.small,color=color,opacity=min(1,left/.25))
    size = 25+round(7*left/.85)
    if kind == "scrap":
        hud.asset("scrap",1250,y,size,size)
    else:
        draw_icon(kind,1250,y,size)
    hud.text(1206,y,str(value),centered=True,font=hud.title)



def currency(hud,game):
    currency_row(hud,game.rewards,'scrap')
    currency_row(hud,game.rewards,'gold')
    currency_row(hud,game.rewards,'jade')
    key(hud,'Tab',1206,16,38)
    hud.text(1235,16,'장비','Gear',font=hud.small,color=GOLD)


def draw(hud,game):
    import sdl2
    sdl2.SDL_SetRenderDrawBlendMode(p2d.renderer,sdl2.SDL_BLENDMODE_BLEND)
    player(hud,game)
    skills(hud,game)
    currency(hud,game)
