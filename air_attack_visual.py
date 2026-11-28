"""기본 방망이 공중 단타의 9프레임 데모. 전투 시간/판정은 읽기 전용."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'Sprite_sheet' / 'Hero_air_attack_demo_v1'
ATLAS = json.loads((ROOT / 'atlas.json').read_text(encoding='utf-8'))['hero_air']
# 발/방망이의 좌우 이동으로 몸통이 흔들리지 않도록 몸 중심을 기준으로 둔다.
PIVOT_X = (220,225,225,215,220,220,215,220,220)


def enabled(player):
    a = player.attack
    return (player.weapon == 'basic' and player.hp > 0 and a is not None
            and a.airborne and a.phase != 'DONE')


def frame(attack):
    d = attack.data
    if attack.phase == 'STARTUP':
        offset, age, duration = 0, attack.elapsed, d.startup
    elif attack.phase == 'ACTIVE':
        offset, age, duration = 3, attack.elapsed-d.startup, d.active
    else:
        offset, age, duration = 6, attack.elapsed-d.startup-d.active, d.recovery
    return offset + min(2,max(0,int(age/max(duration,1e-9)*3)))


def source_rect(index):
    x,y,w,h = ATLAS['frames'][index]['cell']
    return x,ATLAS['size'][1]-y-h,w,h


def geometry(player):
    index = frame(player.attack)
    f = ATLAS['frames'][index]
    x,y,w,h = f['cell']
    px,py = PIVOT_X[index], f['foot'][1]-y
    if player.attack.facing < 0:
        px = w-px
    scale = 82/280*player.body_scale
    return (player.x+player.width/2+(w/2-px)*scale,
            player.y+(py-h/2)*scale,w*scale,h*scale)
