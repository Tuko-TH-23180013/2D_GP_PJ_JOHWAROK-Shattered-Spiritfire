"""Three-column bronze equipment board using existing demo sprites."""
from math import sin
from equipment import ITEMS, Equipment, inscription_bonus, next_threshold
from reward_chest_ui import inside
import growth_settings as cfg

GOLD=(188,151,104)
CYAN=(97,224,235)
PALE=(238,225,204)
MUTED=(114,118,139)


def buttons(game):
    result=[('close',(1100,618,1175,652),'닫기','Close')]
    for i in range(len(game.gear.equipment.slots)):
        x,y=420+i%3*96,477-i//3*95
        result.append((f'slot:{i}',(x,y,x+86,y+86),'',''))
    for i,form in enumerate(game.gear.equipped_forms):
        x=110+i*132
        result.append((f'form:{form}',(x,280,x+120,365),
                       '기본 방망이' if form=='basic' else '거대 방망이',form))
    for i,name in enumerate(('enlarge','blink')):
        if name in game.abilities.owned:
            x=110+i*132
            result.append((f'ability:{name}',(x,130,x+120,215),
                           '거대화' if name=='enlarge' else '축지',name))
    result.append(('apply',(835,112,1125,152),
                   '선택한 칸에 장착' if game.gear.pending else '선택 장비 해제',
                   'Replace selected' if game.gear.pending else 'Unequip selected'))
    return result


def pointer(game,point):
    return point[0],point[1]-game.gear.menu.offset


def skill_slots():
    return (('A',(110,375,230,430)),('S',(242,375,362,430)))


def hovered_skill(game):
    if not game.gear.open:
        return None
    return next((key for key,rect in skill_slots()
                 if inside(pointer(game,game.inputs.mouse),rect)),None)


def handle_clicks(game):
    gear=game.gear
    if not gear.open:
        return
    for point in game.inputs.clicks:
        if gear.editing_form is not None:
            pos = pointer(game,point)
            if inside(pos,PICKER_CLOSE):
                gear.editing_form = None
            else:
                for form,rect in picker_cards(gear):
                    if inside(pos,rect):
                        gear.select_form(game,form)
                        break
            return
        for action,rect,_,_ in buttons(game):
            if not inside(pointer(game,point),rect):
                continue
            if action=='close':
                gear.toggle(game.player)
                return
            if action.startswith('slot:'):
                gear.menu.selected=int(action.split(':')[1])
            elif action=='apply':
                if gear.menu.flash > 0:
                    return
                gear.replace(gear.menu.selected,game.player)
                from equipment_presentation import CHANGE_SECONDS
                gear.menu.flash=CHANGE_SECONDS
                return
            elif action.startswith('form:'):
                if gear.can_change_form(game):
                    gear.editing_form = gear.equipped_forms.index(action.split(':')[1])
                return
            elif action.startswith('ability:') and gear.can_change_ability(game):
                game.abilities.equip(action.split(':')[1])
            break


PICKER_CLOSE = (935,507,1000,546)

def picker_cards(gear):
    for i,form in enumerate(gear.unlocked_forms):
        x,y = 280 + i%3*245, 305 - i//3*140
        yield form,(x,y,x+226,y+134)


def draw_picker(hud,game):
    from archive_menu import TECHNIQUES,training_status
    from loadout_help import describe
    gear=game.gear
    slot=gear.editing_form
    frame((240,145,1040,565),CYAN)
    hud.text(283,530,f'방망이 편성 · {slot+1}번 칸',font=hud.title)
    frame(PICKER_CLOSE)
    hud.text(968,528,'닫기',centered=True)
    for form,rect in picker_cards(gear):
        name,_,icon,_=describe('form:'+form)
        used=form in gear.equipped_forms
        status=('이 칸에 장착' if form==gear.equipped_forms[slot] else '다른 칸에 장착 중') if used else '선택하여 장착'
        frame(rect,MUTED if used else CYAN)
        x=(rect[0]+rect[2])/2
        y=rect[1]
        hud.asset(icon,x-69,y+99,45,45)
        hud.text(x+17,y+100,name,centered=True)
        hud.text(x,y+70,'출정 단련 · '+cfg.TEMPER_STAGES[game.rewards.temper_levels.get(form,0)],centered=True,font=hud.small)
        hud.text(x,y+52,training_status(game,form),centered=True,font=hud.small,color=GOLD)
        if form in TECHNIQUES:
            hud.text(x,y+29,TECHNIQUES[form][2],centered=True,font=hud.small)
        hud.text(x,y+9,status,centered=True,font=hud.small,color=MUTED if used else CYAN)
    hud.text(640,171,'같은 방망이는 한 칸에만 장착할 수 있습니다',centered=True,font=hud.small)


def comparison(game):
    gear=game.gear
    clone=Equipment()
    clone.slots=list(gear.equipment.slots)
    clone.equip(gear.menu.selected,gear.pending.item_id if gear.pending else None)
    before,after=gear.equipment.calculate(),clone.calculate()
    return {key:getattr(after,key)-getattr(before,key) for key in before.__dataclass_fields__},clone.counts()


def frame(rect,color=GOLD,fill=(19,23,39)):
    from pico2d import pico2d as p2d
    l,b,r,t=rect
    p2d.draw_rectangle(l,b,r,t,*fill,filled=True)
    p2d.draw_rectangle(l,b,r,t,*color)
    p2d.draw_rectangle(l+3,b+3,r-3,t-3,*color,a=110)
    for x,y in ((l,b),(r-9,b),(l,t-9),(r-9,t-9)):
        p2d.draw_rectangle(x,y,x+9,y+9,*color)
        p2d.draw_rectangle(x+3,y+3,x+6,y+6,*color,filled=True)


def draw_portrait(game):
    from motion_visual import ATLAS,BODY_HEIGHT,source_rect
    form=game.player.weapon
    index=int(game.gear.menu.clock*2)%2
    data=ATLAS[form+'_motion']['frames'][index]
    x,y,w,h=data['cell']
    px,py=data['foot']
    # Fit both idle frames including the giant club below the section title.
    tallest=max(f['foot'][1]-f['content'][1] for f in ATLAS[form+'_motion']['frames'][:2])
    scale=min(125/BODY_HEIGHT[form],130/tallest)
    game.visuals.motion_images[form].clip_draw(*source_rect(form,index),
        235+(w/2-(px-x))*scale,439+((py-y)-h/2)*scale,w*scale,h*scale)


def draw_board(hud,game):
    from pico2d import pico2d as p2d
    from reward_icons import draw as icon
    gear,p=game.gear,game.player
    cue=gear.menu
    frame((80,75,1200,665))
    frame((95,615,1185,655),fill=(25,27,42))
    hud.text(640,635,'장비','Equipment',font=hud.title,centered=True)
    for rect in ((100,110,380,595),(405,110,715,595),(740,170,1180,595)):
        frame(rect,color=(94,82,83),fill=(16,20,34))
    for x,ko,en in ((240,'현재 폼','Current form'),(560,'장착 아이템','Equipment'),(960,'아이템 정보','Item details')):
        hud.text(x,578,ko,en,centered=True,color=GOLD)
    p2d.draw_rectangle(153,433,323,437,*GOLD,filled=True)
    draw_portrait(game)
    for i in range(7):
        x,y=170+i*22,438+int(3*sin(cue.clock*2+i))
        p2d.draw_rectangle(x,y,x+3,y+7,*CYAN,filled=True)
    can_change=gear.can_change_form(game)
    hud.text(240,260,'방망이를 눌러 편성' if can_change else '방망이 편성은 장터에서',
             'Form / ability ready' if can_change else 'Locked in combat',
             centered=True,font=hud.small,color=CYAN if can_change else MUTED)
    hud.text(240,236,'특수 능력','Special ability',centered=True,color=GOLD)
    if not game.abilities.owned:
        hud.asset('skill_locked',240,173,52,52)
        hud.text(240,129,'혼법함에서 획득','Find ability chest',centered=True,font=hud.small)
    preview=cue.selected
    for action,rect,ko,en in buttons(game):
        l,b,r,t=rect
        hover=gear.open and inside(pointer(game,game.inputs.mouse),rect)
        selected=action in (f'slot:{cue.selected}',f'form:{p.weapon}',f'ability:{game.abilities.equipped}')
        locked=(action.startswith('form:') and not can_change or action.startswith('ability:') and not gear.can_change_ability(game))
        color=CYAN if hover else GOLD if selected else MUTED
        frame(rect,color,(29,32,47) if selected else (20,23,37))
        if action.startswith('slot:'):
            i=int(action.split(':')[1])
            key=gear.equipment.slots[i]
            if hover:
                preview=i
            if key:
                icon(game.visuals.reward_items,key,(l+r)/2,(b+t)/2,64)
            else:
                hud.text((l+r)/2,(b+t)/2,'빈 칸','Empty',centered=True,color=MUTED)
            if selected:
                hud.text(r-13,t-12,'◆','*',centered=True,font=hud.small,color=GOLD)
        elif action.startswith('form:'):
            hud.asset('weapon_basic' if action.endswith('basic') else 'weapon_heavy',(l+r)/2,b+50,50,50)
            hud.text((l+r)/2,b+14,ko,en,centered=True,font=hud.small,color=MUTED if locked else PALE)
        elif action.startswith('ability:'):
            hud.asset('skill_slash' if action.endswith('enlarge') else 'skill_spirit',(l+r)/2,b+52,45,45)
            hud.text((l+r)/2,b+14,ko,en,centered=True,font=hud.small,color=MUTED if locked else PALE)
        else:
            hud.text((l+r)/2,(b+t)/2,ko,en,centered=True,font=hud.small)
    hud.text(560,267,'현재 능력치','Current stats',centered=True,color=GOLD)
    lines=[(f'체력 {p.hp} / {p.max_hp}',f'HP {p.hp} / {p.max_hp}'),
           (f'공격 ×{p.damage_multiplier:.2f}',f'ATK x{p.damage_multiplier:.2f}'),
           (f'받는 피해 감소 {p.damage_reduction:.0%}',f'Damage reduction {p.damage_reduction:.0%}'),
           (f'파쇄 ×{p.stagger_multiplier:.2f}',f'Stagger x{p.stagger_multiplier:.2f}')]
    for i,(ko,en) in enumerate(lines):
        hud.text(430,237-i*29,ko,en)
    key=gear.equipment.slots[preview]
    if key:
        data=ITEMS[key]
        icon(game.visuals.reward_items,key,802,523,70)
        hud.text(850,544,data.name,key)
        hud.text(850,517,'각인 · '+data.inscription,'Inscription: '+{'맹공':'Assault','수호':'Guard','파쇄':'Break','생명':'Vitality','투지':'Resolve'}[data.inscription],font=hud.small,color=CYAN)
        s=data.stats
        hud.text(765,472,f'공격 +{s.attack:.0%}   최대 체력 +{s.hp}',f'ATK +{s.attack:.0%} / Max HP +{s.hp}')
        hud.text(765,446,f'피해 감소 +{s.reduction:.0%}   파쇄 +{s.stagger:.0%}',f'DR +{s.reduction:.0%} / Stagger +{s.stagger:.0%}')
    else:
        hud.text(960,523,'아이템을 장착할 빈 자리','An empty equipment slot',centered=True)
    delta,future=comparison(game)
    if gear.pending:
        name=gear.pending.item_id
        icon(game.visuals.reward_items,name,790,405,36)
        hud.text(820,414,'교체 후보: '+ITEMS[name].name,'Candidate: '+name,font=hud.small,color=GOLD)
        hud.text(820,394,f'공격 {delta["attack"]:+.0%}  HP {delta["hp"]:+g}  감소 {delta["reduction"]:+.0%}  파쇄 {delta["stagger"]:+.0%}',
                 f'ATK {delta["attack"]:+.0%} HP {delta["hp"]:+g} DR {delta["reduction"]:+.0%} STG {delta["stagger"]:+.0%}',font=hud.small)
    else:
        hud.text(960,409,'슬롯 선택 후 아래 버튼으로 해제','Select a slot, then Unequip',centered=True,font=hud.small,color=MUTED)
    hud.text(960,369,'각인','Inscriptions',centered=True,color=GOLD)
    counts=gear.equipment.counts()
    for i,(name,en) in enumerate((('맹공','Assault'),('수호','Guard'),('파쇄','Break'),('생명','Vitality'),('투지','Resolve'))):
        y=340-i*34
        count = counts[name]
        first = cfg.INSCRIPTION_TIERS[0][0]
        active = count >= first
        color=CYAN if active else MUTED
        frame((758,y-16,1162,y+15),color if cue.flash>0 else (68,67,83))
        label=f'{name}  {counts[name]}/{next_threshold(count)}'
        eng=f'{en}  {counts[name]}/{next_threshold(count)}'
        if gear.pending:
            label+=f' → {future[name]}'
            eng+=f' -> {future[name]}'
        hud.text(774,y,label,eng,color=color)
        shown = future[name] if gear.pending else count
        bonus=inscription_bonus(name,shown if gear.pending else max(first,shown))
        effect=f'공격 +{bonus.attack:.0%}' if name=='맹공' else f'피해 감소 +{bonus.reduction:.0%}' if name=='수호' else f'체력 +{bonus.hp}' if name=='생명' else f'공격 +{bonus.attack:.0%} · 파쇄 +{bonus.stagger:.0%}' if name=='투지' else f'파쇄 +{bonus.stagger:.0%}'
        hud.text(910,y,effect,font=hud.small,color=color)
        for n,(need,_) in enumerate(cfg.INSCRIPTION_TIERS):
            hud.asset('dash_ready' if shown>=need else 'dash_empty',1090+n*18,y-2,15,21)
    draw_skill_slots(hud,game)
    draw_loadout_help(hud,game)
    if gear.editing_form is not None:
        draw_picker(hud,game)
        return
    hud.text(640,91,'Tab 닫기 · 마우스로 선택 · 미장착품은 바닥에 놓임',
             'Tab close / Mouse select / Closing cancels pending replacement',centered=True,font=hud.small,color=GOLD)
    if cue.progress<1:
        x=100+1080*cue.progress
        p2d.draw_rectangle(100,661,x,664,*CYAN,filled=True)
        p2d.draw_rectangle(x-3,655,x+3,669,*CYAN,filled=True)


def draw_skill_slots(hud,game):
    from skill_catalog import get_skill,state
    from Ui.HUD.skill_icons import draw as draw_icon
    hover=hovered_skill(game)
    for key,rect in skill_slots():
        l,b,r,t=rect
        info=get_skill(game.player.weapon,key)
        frame(rect,CYAN if hover==key else GOLD if info else MUTED)
        draw_icon(hud,info,l+27,(b+t)/2,45)
        hud.text(l+82,t-15,key+' 스킬',key+' Skill',centered=True,font=hud.small,color=CYAN)
        hud.text(l+82,b+17,info.name if info else '준비 중',
                 info.english if info else 'Coming soon',centered=True,font=hud.small)
    if hover is None:
        return
    info=get_skill(game.player.weapon,hover)
    # 기존 상세 영역을 호버 동안 사용한다. 슬롯 선택/교체 후보는 변경하지 않는다.
    frame((748,178,1172,592),CYAN,fill=(16,20,34))
    hud.text(960,570,'전투 스킬 정보','Combat skill',centered=True,color=GOLD)
    draw_icon(hud,info,803,516,78)
    hud.text(860,540,info.name if info else hover+' 스킬 준비 중',
             info.english if info else hover+' skill coming soon',font=hud.title)
    hud.text(860,514,hover+' · 현재 폼 전투 스킬',hover+' / Current form skill',font=hud.small,color=CYAN)
    if info is None:
        hud.text(770,460,'현재 폼의 이 스킬은 아직 구현되지 않았습니다.',
                 'This skill is not implemented for the current form.',font=hud.small,color=MUTED)
        return
    from shop import temper_help
    level = game.player.temper_level
    hint = temper_help(game.player.weapon)[1 if hover=="A" else 2] if level else "화로에서 방망이를 단련하세요"
    hud.text(770,211,f"단련 {cfg.TEMPER_STAGES[level]} · {hint}",font=hud.small,color=GOLD)
    remaining,charges,_=state(game.player,info)
    status=(f'남은 횟수 {charges}/{info.max_charges()} · 다음 회복 {remaining:.1f}초'
            if charges is not None else f'남은 재사용 시간 {remaining:.1f}초')
    english=(f'Charges {charges}/{info.max_charges()} / Recharge {remaining:.1f}s'
             if charges is not None else f'Cooldown remaining {remaining:.1f}s')
    hud.text(770,464,status,english,font=hud.small,color=CYAN)
    for i,(ko,en) in enumerate(info.details()):
        hud.text(770,430-i*30,ko,en,font=hud.small)


def hovered_loadout(game):
    if not game.gear.open:
        return None
    return next((action for action,rect,_,_ in buttons(game)
                 if action.startswith(('form:', 'ability:'))
                 and inside(pointer(game,game.inputs.mouse),rect)),None)


def draw_loadout_help(hud,game):
    from loadout_help import describe
    action=hovered_loadout(game)
    if action is None:
        return
    name,english,icon,lines=describe(action)
    frame((748,178,1172,592),CYAN,fill=(16,20,34))
    hud.text(960,570,'방망이 특징' if action.startswith('form:') else '특수능력',
             'Weapon' if action.startswith('form:') else 'Special ability',centered=True,color=GOLD)
    hud.asset(icon,803,516,78,78)
    hud.text(860,540,name,english,font=hud.title)
    hud.text(860,514,'Space로 전환' if action.startswith('form:') else 'Shift로 사용',
             'Space to switch' if action.startswith('form:') else 'Shift to use',font=hud.small,color=CYAN)
    for i,(ko,en) in enumerate(lines):
        hud.text(770,440-i*30,ko,en,font=hud.small)
    if action.startswith('form:'):
        from shop import temper_help
        form = action.split(':')[1]
        level = game.player.temper_levels.get(form,0)
        hint = temper_help(form)[0] if level else "화로에서 방망이를 단련하세요"
        hud.text(770,244,f"단련 {cfg.TEMPER_STAGES[level]} · {hint}",font=hud.small,color=GOLD)
    if action.startswith('form:'):
        from archive_menu import training_status
        hud.text(770,272,training_status(game,form),font=hud.small,color=GOLD)
        hint = '클릭해서 이 칸의 방망이 선택' if game.gear.can_change_form(game) else '방망이 편성은 장터에서 가능합니다'
    else:
        hint = '클릭하면 장착합니다' if game.gear.can_change_ability(game) else '전투 후 장착할 수 있습니다'
    hud.text(770,210,hint,font=hud.small,color=CYAN)


def draw(hud,game):
    from pico2d import pico2d as p2d
    import sdl2
    from Ui.HUD.Equipment.field_prompt import draw as draw_field
    draw_field(hud,game)
    cue=game.gear.menu
    if not game.gear.open and cue.progress<=0:
        return
    if not hasattr(hud,'equipment_canvas'):
        from Ui.HUD.Equipment.canvas import EquipmentCanvas
        hud.equipment_canvas=EquipmentCanvas()
    sdl2.SDL_SetRenderDrawBlendMode(p2d.renderer,sdl2.SDL_BLENDMODE_BLEND)
    p2d.draw_rectangle(0,0,1279,719,4,6,14,a=round(175*cue.progress),filled=True)
    hud.equipment_canvas.draw(lambda:draw_board(hud,game),cue.progress,cue.offset)
