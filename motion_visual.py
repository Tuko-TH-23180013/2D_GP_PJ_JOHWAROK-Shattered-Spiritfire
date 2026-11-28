"""두 폼 이동 시트. 물리 상태를 읽기만 하는 데모 표현."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'Sprite_sheet' / 'Hero_motion_demo_v1'
ATLAS = json.loads((ROOT / 'atlas.json').read_text(encoding='utf-8'))
BODY_HEIGHT = {'basic':330, 'giant':280}
RUN_RATE = {'basic':12, 'giant':9}  # 재생 속도만 다르며 실제 이동 속도는 유지.


def enabled(player):
    return player.hp > 0 and (player.attack is None or player.attack.phase == 'DONE')


def frame(player, animation):
    if player.dash_remaining > 1e-9:
        return 5
    if not player.grounded:
        if player.vy > 0:
            return 8 if player.jumps_used >= 2 else 6
        return 7
    if animation.frame in (2,3,4,5):
        return (2,3,4,3)[int(animation.walk_clock*RUN_RATE[player.weapon])%4]
    return int(animation.clock*2)%2


def source_rect(weapon,index):
    sheet = ATLAS[weapon+'_motion']
    x,y,w,h = sheet['frames'][index]['cell']
    return x,sheet['size'][1]-y-h,w,h


def facing(player):
    return player.dash_direction if player.dash_remaining > 1e-9 else player.facing


def geometry(player,animation):
    f = ATLAS[player.weapon+'_motion']['frames'][frame(player,animation)]
    x,y,w,h = f['cell']
    px,py = f['foot']
    px,py = px-x,py-y
    if facing(player) < 0:
        px = w-px
    scale = 82/BODY_HEIGHT[player.weapon]*player.body_scale
    return (player.x+player.width/2+(w/2-px)*scale,
            player.y+(py-h/2)*scale,w*scale,h*scale)
