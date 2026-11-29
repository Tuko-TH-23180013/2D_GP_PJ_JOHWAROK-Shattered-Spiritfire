"""판정과 독립적인 임시 공격 예고. 이동 공격은 예정 경로를 표시한다."""
from dataclasses import dataclass
from world import Rect


@dataclass(frozen=True)
class Telegraph:
    bounds: Rect
    start: tuple
    end: tuple
    progress: float
    direction_only: bool = False


def attack_telegraph(actor):
    attack = actor.attack
    if actor.hp <= 0 or attack is None or attack.phase != 'STARTUP':
        return None
    box = attack.bounds
    start = (actor.x + actor.width / 2, actor.y + actor.height / 2)
    dx = dy = 0
    kind = getattr(actor, 'kind', '')
    pattern = getattr(actor, 'pattern', '')
    if kind == 'hahoe' and pattern == 'SWEEP':
        return Telegraph(attack.warning,start,start,min(1,attack.elapsed/attack.data.startup))
    if kind == 'hahoe' and pattern == 'DRAW':
        return Telegraph(attack.warning,start,
                         (attack.end_x+actor.width/2,start[1]),
                         min(1,attack.elapsed/attack.data.startup))
    if kind == 'hahoe' and pattern == 'COMBO':
        return None  # 평타는 준비 자세로 예고. 붉은 전체 범위는 후속 스킬 전용.
    if kind == 'ember':
        # 실제 사거리(속도×수명)와 분리한 짧은 발사 방향 예고.
        start = (actor.x + (actor.width if attack.facing > 0 else 0), start[1])
        dx = attack.facing * 64
        box = Rect(start[0] - 12, start[1] - 9, start[0] + 12, start[1] + 9)
    elif kind == 'sotdae':
        vx, vy = actor.dive_velocity
        dx, dy = vx * attack.data.active, vy * attack.data.active
    elif kind == 'mask':
        dx = attack.facing * 260 * attack.data.active
    elif kind in ('onggi', 'jige') or pattern in ('RUSH', 'THRUST'):
        speed = {'onggi': 180, 'jige': 390}.get(kind, 600 if pattern == 'RUSH' else 210)
        dx = attack.facing * speed * attack.data.active
    bounds = Rect(min(box.left, box.left + dx), min(box.bottom, box.bottom + dy),
                  max(box.right, box.right + dx), max(box.top, box.top + dy))
    end = (start[0] + dx, start[1] + dy) if dx or dy else (
        box.right if attack.facing > 0 else box.left, (box.bottom + box.top) / 2)
    return Telegraph(bounds, start, end, min(1, attack.elapsed / max(.001, attack.data.startup)),kind == 'ember')


def warning_pixels(cue, spacing=10):
    """작은 네모의 중심 목록. 원거리는 짧은 점선 화살표만 반환."""
    if cue.direction_only:
        sx,sy = cue.start
        ex,ey = cue.end
        direction = 1 if ex >= sx else -1
        points = [(sx+(ex-sx)*i/8,sy+(ey-sy)*i/8) for i in range(1,9)]
        points.extend((ex-direction*d,ey+s*d*.5) for d in (6,12) for s in (-1,1))
        return tuple(points)
    b = cue.bounds
    nx = max(1,int((b.right-b.left)/spacing))
    ny = max(1,int((b.top-b.bottom)/spacing))
    return tuple([(b.left+(b.right-b.left)*i/nx,y) for i in range(nx+1) for y in (b.bottom,b.top)]
                 +[(x,b.bottom+(b.top-b.bottom)*i/ny) for i in range(1,ny) for x in (b.left,b.right)])
