"""거대 방망이 데모 표현. 물리/공격 상태를 변경하지 않는다."""
import json
from math import sin, pi
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'Sprite_sheet' / 'Hero_giant_demo_v1'
ATLAS = json.loads((ROOT / 'atlas.json').read_text(encoding='utf-8'))
SCALE = 82 / 260
HOP_HEIGHT = 8  # 월드 단위 시험값. 피격 위치와 크게 벌어지지 않게 제한.
# 무기가 발보다 낮은 셀은 자동 알파 기준점 대신 실제 두 발 중심 사용.
FEET = ((214,373),(125,373),(195,330),(240,356),(150,356),
        (155,356),(240,357),(110,357),(140,357))


def active_attack(player):
    return player.attack is not None and player.attack.phase != 'DONE' and player.hp > 0


def frame(player, animation):
    if active_attack(player):
        a = player.attack
        phase = {'STARTUP':0,'ACTIVE':1,'RECOVERY':2}[a.phase]
        if a.airborne or not player.grounded:
            return (2,7,8)[phase]
        if a.combo_index == 1 and a.phase == 'STARTUP' and a.elapsed > a.data.startup*.4:
            return 2
        return 3 + a.combo_index*3 + phase
    if not player.grounded:
        return 2
    return 1 if animation.frame in (2,3,4,5,9) else 0


def hop(player):
    if not active_attack(player):
        return 0
    a = player.attack
    if not player.grounded or a.airborne or a.combo_index != 1 or a.phase != 'STARTUP':
        return 0
    return HOP_HEIGHT * sin(pi * a.elapsed / a.data.startup) * player.body_scale


def source_rect(name,index,content=False):
    sheet = ATLAS[name]
    f = sheet['frames'][index]
    x,y,w,h = f['content'] if content else f['cell']
    return x,sheet['size'][1]-y-h,w,h


def geometry(player, animation):
    index = frame(player,animation)
    _,_,w,h = ATLAS['hero_giant']['frames'][index]['cell']
    px,py = FEET[index]
    facing = player.attack.facing if active_attack(player) else player.dash_direction if player.dash_remaining > 0 else player.facing
    if facing < 0:
        px = w-px
    scale = SCALE * player.body_scale
    return (player.x+player.width/2+(w/2-px)*scale,
            player.y+(py-h/2)*scale+hop(player),w*scale,h*scale)


def effect(player):
    if not active_attack(player):
        return None
    a = player.attack
    if a.phase == 'STARTUP':
        return None
    if a.phase == 'RECOVERY':
        age = a.elapsed-a.data.startup-a.data.active
        if age >= .10:
            return None
        column,opacity = 2,.5*(1-age/.10)
    else:
        column = min(2,int((a.elapsed-a.data.startup)/a.data.active*3))
        opacity = 1
    # 공중에는 돌 파편이 없는 내려찍기 첫 프레임만 사용.
    index = 3 if a.airborne or not player.grounded else a.combo_index*3+column
    return index,opacity,a.bounds


def ground_impact(player, world):
    if not active_attack(player) or not player.grounded:
        return None
    a = player.attack
    if a.airborne or a.combo_index != 1 or a.phase != 'ACTIVE':
        return None
    b = a.bounds
    x = (b.left+b.right)/2
    # 캐릭터 발밑뿐 아니라 실제 효과 위치의 지면도 확인(발판 끝 허공 방지).
    for rect in world.solids:
        if rect.left <= x <= rect.right and abs(rect.top-player.y) < 2:
            return x,rect.top
    return None
