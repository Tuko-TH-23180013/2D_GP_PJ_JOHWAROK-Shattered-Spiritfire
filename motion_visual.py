"""두 폼 이동 시트. 물리 상태를 읽기만 하는 데모 표현."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'Sprite_sheet' / 'Hero_motion_demo_v1'
ATLAS = json.loads((ROOT / 'atlas.json').read_text(encoding='utf-8'))
BODY_HEIGHT = {'basic':330, 'giant':280}
RUN_ROOT = ROOT.parent / 'Hero_run_demo_v2'
RUN_ATLAS = json.loads((RUN_ROOT / 'atlas.json').read_text(encoding='utf-8'))
STRIDE_DISTANCE = {'basic':160, 'giant':180}  # 한 주기의 실제 이동 거리 시험값.
RUN_PIVOT_X = (220,230,245,240,240,245,225,230,240)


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
        return 9 + int(animation.run_distance / STRIDE_DISTANCE[player.weapon]*9)%9
    return int(animation.clock*2)%2


def source_rect(weapon,index):
    sheet = RUN_ATLAS[weapon+'_run'] if index >= 9 else ATLAS[weapon+'_motion']
    index = index-9 if index >= 9 else index
    x,y,w,h = sheet['frames'][index]['cell']
    return x,sheet['size'][1]-y-h,w,h


def facing(player):
    return player.dash_direction if player.dash_remaining > 1e-9 else player.facing


def geometry(player,animation):
    index = frame(player,animation)
    running = index >= 9
    f = (RUN_ATLAS[player.weapon+'_run']['frames'][index-9] if running else
         ATLAS[player.weapon+'_motion']['frames'][index])
    x,y,w,h = f['cell']
    px,py = f['foot']
    px,py = px-x,py-y
    if running:
        # 디딘 발이 교대할 때 발끝 기준점이 좌우로 튀지 않게 몸통 기준으로 고정.
        px = RUN_PIVOT_X[index-9]
    if facing(player) < 0:
        px = w-px
    scale = 82/(330 if running else BODY_HEIGHT[player.weapon])*player.body_scale
    return (player.x+player.width/2+(w/2-px)*scale,
            player.y+(py-h/2)*scale,w*scale,h*scale)
