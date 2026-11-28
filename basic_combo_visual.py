"""기본 지상 3타 시트 및 지상/공중 판정 기반 데모 이펙트."""
import json
from pathlib import Path
from dataclasses import dataclass
from world import Rect

ROOT = Path(__file__).resolve().parent / 'Sprite_sheet' / 'Hero_basic_combo_demo_v2'
ATLAS = json.loads((ROOT / 'atlas.json').read_text(encoding='utf-8'))
REFERENCE_BODY_HEIGHT = 260
DISPLAY_BODY_HEIGHT = 82  # 기존 주인공과 비슷한 월드 높이, 카메라와 독립.
FX_AFTERGLOW = .08


def detailed_attack(player):
    attack = player.attack
    return (attack is not None and player.weapon == 'basic' and not attack.airborne
            and player.hp > 0 and attack.phase != 'DONE')


def frame_index(attack):
    phase = {'STARTUP': 0, 'ACTIVE': 1, 'RECOVERY': 2, 'DONE': 2}[attack.phase]
    return attack.combo_index * 3 + phase


def source_rect(sheet_name, index, content=False):
    sheet = ATLAS[sheet_name]
    frame = sheet['frames'][index]
    if content:
        x,y,w,h = frame['content']
        cx,cy,cw,ch = frame['cell']
        left,top = max(cx,x-8),max(cy,y-8)
        right,bottom = min(cx+cw,x+w+8),min(cy+ch,y+h+8)
        x,y,w,h = left,top,right-left,bottom-top
    else:
        x,y,w,h = frame['cell']
    return x,sheet['size'][1]-y-h,w,h


def hero_geometry(player):
    index = frame_index(player.attack)
    frame = ATLAS['hero_basic_combo']['frames'][index]
    x,y,w,h = frame['cell']
    px,py = frame['foot']
    px,py = px-x,py-y
    if player.attack.facing < 0:
        px = w-px
    scale = DISPLAY_BODY_HEIGHT/REFERENCE_BODY_HEIGHT*player.body_scale
    return (player.x+player.width/2+(w/2-px)*scale,
            player.y+(py-h/2)*scale,w*scale,h*scale)


@dataclass(frozen=True)
class Effect:
    frame: int
    bounds: Rect
    opacity: float
    hit: bool


def effect(player):
    from air_attack_visual import enabled as airborne_attack
    if not detailed_attack(player) and not airborne_attack(player):
        return None
    attack = player.attack
    if attack.phase == 'ACTIVE':
        t = (attack.elapsed-attack.data.startup)/attack.data.active
        frame = 0 if t < .25 else 1 if t < .72 else 2
        opacity = 1.0
    elif attack.phase == 'RECOVERY':
        age = attack.elapsed-attack.data.startup-attack.data.active
        if age >= FX_AFTERGLOW:
            return None
        frame,opacity = 2,.45*(1-age/FX_AFTERGLOW)
    else:
        return None
    return Effect(attack.combo_index*3+frame,attack.bounds,opacity,bool(attack.hit_targets))
