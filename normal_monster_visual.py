"""일반 적 7종 디테일 데모. 기존 전투 타이밍과 사망 수명은 유지."""
import json
from pathlib import Path
from monster_sprites import duration

ROOT = Path(__file__).resolve().parent / 'Sprite_sheet/Monster/normal/detail_demo_v2'
ATLAS = json.loads((ROOT / 'atlas.json').read_text(encoding='utf-8'))


def frame(actor):
    if actor.hp <= 0:
        return 7 if actor.death_age < duration(actor.kind+'_death')*.4 else 8
    if getattr(actor,'skill_stun_remaining',0)>0:
        return 0  # 다운/기절 자세 대신 원래 서 있는 자세와 머리 위 표식.
    if actor.hitstun_remaining > 0:
        return 6
    a = actor.attack
    if a is not None:
        if a.phase == 'STARTUP':
            return 2 if a.elapsed < a.data.startup*.45 else 3
        return 4 if a.phase == 'ACTIVE' else 5
    return 1 if actor.state in ('CHASE','PATROL') else 0


def source_rect(kind,index):
    sheet = ATLAS[kind]
    x,y,w,h = sheet['frames'][index]['cell']
    return x,sheet['size'][1]-y-h,w,h


def geometry(actor):
    sheet = ATLAS[actor.kind]
    f = sheet['frames'][frame(actor)]
    x,y,w,h = f['cell']
    # 대기 몸 높이를 고정 기준으로 삼아 공격 준비 때 커지고 회수 때 작아지는 현상 방지.
    scale = actor.height/sheet['frames'][0]['content'][3]
    cx,cy,cw,ch = f['content']
    px = cx-x+cw/2
    py = cy-y+ch/2 if actor.flying else f['foot'][1]-y
    facing = actor.attack.facing if actor.attack else actor.facing
    if facing < 0:
        px = w-px
    anchor_y = actor.y+actor.height/2 if actor.flying else actor.y
    return (actor.x+actor.width/2+(w/2-px)*scale,
            anchor_y+(py-h/2)*scale,w*scale,h*scale)


def opacity(actor):
    if actor.hp > 0:
        return 1
    t = actor.death_age/duration(actor.kind+'_death')
    return max(0,min(1,(1-t)/.35))
