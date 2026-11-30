"""Final expedition record, drawn over the last frame of the death animation."""
from collections import Counter
import sdl2
from pico2d import pico2d as p
from equipment import ITEMS, inscription_bonus
from equipment_ui import frame, GOLD, CYAN
from growth_settings import INSCRIPTION_TIERS
from reward_icons import draw as icon


def draw(hud,game,items,inscriptions,time_label,*,victory=False):
    sdl2.SDL_SetRenderDrawBlendMode(p.renderer,sdl2.SDL_BLENDMODE_BLEND)
    p.draw_rectangle(0,0,1279,719,8,9,21,a=160,filled=True)
    frame((182,115,1098,615),color=GOLD)
    title = ('장승마을 수호신 격파', 'Jangseung Village cleared') if victory else ('혼불이 꺼졌습니다', 'Your spiritfire faded')
    hud.text(640,567,*title,font=hud.title,centered=True,color=CYAN if victory else (243,228,207))
    hud.text(640,526,'플레이 시간  '+time_label,'Play time  '+time_label,centered=True,color=GOLD)
    p.draw_line(226,498,1054,498,*GOLD)
    hud.text(235,464,'장착한 유물','Equipped relics',color=GOLD)
    hud.text(728,464,'발동한 각인','Active inscriptions',color=GOLD)
    for i,(key,count) in enumerate(Counter(items).items()):
        x,y=246+(i//5)*237,420-(i%5)*47
        icon(game.visuals.reward_items,key,x,y,33)
        suffix=f' ×{count}' if count>1 else ''
        hud.text(x+26,y,ITEMS[key].name+suffix,key+suffix,font=hud.small)
    if not items:
        hud.text(235,420,'장착한 유물 없음','No relics equipped',font=hud.small)
    row=0
    for name,count in inscriptions:
        if count < INSCRIPTION_TIERS[0][0]:
            continue
        stage=sum(count>=need for need,_ in INSCRIPTION_TIERS)
        bonus=inscription_bonus(name,count)
        effects=[label for value,label in ((bonus.hp,f'체력 +{bonus.hp}'),(bonus.attack,f'공격 +{bonus.attack:.0%}'),
                 (bonus.stagger,f'파쇄 +{bonus.stagger:.0%}'),(bonus.reduction,f'피해 감소 +{bonus.reduction:.0%}')) if value]
        y=421-row*57
        hud.text(728,y,f'{name} {stage}단계 · {count}개',color=CYAN)
        hud.text(728,y-23,' · '.join(effects),font=hud.small)
        row+=1
    if not row:
        hud.text(728,420,'발동한 각인 없음','No active inscriptions',font=hud.small)
    p.draw_line(226,200,1054,200,*GOLD)
    if victory:
        hud.text(640,156,'옥석을 챙겨 감투로 돌아갑니다','Returning to the Gamtu with your jade',centered=True)
        return
    hud.text(640,156,'아무 키나 눌러 감투로 돌아가기','Press any key to return to the Gamtu',centered=True)
