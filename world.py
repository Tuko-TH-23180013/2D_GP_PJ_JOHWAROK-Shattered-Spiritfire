"""1단계 연습장과 축별 직사각형 충돌. 화면/SDL에 의존하지 않는다."""

from dataclasses import dataclass
from types import SimpleNamespace


@dataclass(frozen=True)
class Rect:
    left: float
    bottom: float
    right: float
    top: float
    one_way: bool = False


class World:
    def clear_line(self, start, end):
        """Sight ray blocked by solid walls/ceilings, not one-way galleries."""
        point = SimpleNamespace(x=start[0], y=start[1], width=0, height=0)
        x,y = self.sweep_position(point,end[0]-start[0],end[1]-start[1],
                                  tuple(s for s in self.solids if s.one_way))
        return abs(x-end[0]) < 1e-6 and abs(y-end[1]) < 1e-6

    def sweep_position(self, body, dx, dy, ignored=()):
        """몸 전체를 직선으로 쓸어 검사한다. 대각선을 축별 이동으로 꺾지 않는다."""
        fraction = 1.0
        for solid in self.solids:
            if solid.one_way:
                # 일반 점프와 동일: 아래에서 통과, 위에서 하강할 때만 착지.
                if solid in ignored or dy >= 0 or body.y < solid.top - 1e-9:
                    continue
                time = (solid.top - body.y) / dy
                x = body.x + dx * time
                if 0 <= time <= fraction and x < solid.right and x + body.width > solid.left:
                    fraction = time
                continue
            entry, leave = -float('inf'), float('inf')
            for start, delta, low, high in (
                (body.x, dx, solid.left-body.width, solid.right),
                (body.y, dy, solid.bottom-body.height, solid.top),
            ):
                if abs(delta) <= 1e-12:
                    if start <= low or start >= high:
                        entry, leave = 1, -1
                        break
                else:
                    a, b = sorted(((low-start)/delta, (high-start)/delta))
                    entry, leave = max(entry, a), min(leave, b)
            # 접촉면을 따라가거나 멀어지는 이동은 막지 않는다.
            if leave > max(entry, 0) + 1e-12 and entry <= fraction and leave > 0:
                fraction = max(0, entry)
        return body.x + dx*fraction, body.y + dy*fraction

    def __init__(self, solids=None):
        # 피해 시스템 도입 전 무적 여부를 확인하는 임시 위험 구역.
        self.hazards = [Rect(650, 100, 730, 180)] if solids is None else []
        self.solids = list(solids) if solids is not None else [
            Rect(0, 0, 1280, 100),
            Rect(-40, 0, 0, 720),
            Rect(1280, 0, 1320, 720),
            Rect(0, 720, 1280, 760),
            Rect(280, 210, 450, 235, one_way=True),
            Rect(530, 340, 710, 365, one_way=True),
            Rect(810, 470, 1010, 495, one_way=True),
            Rect(1070, 100, 1120, 270),
        ]

    def move_x(self, body, distance):
        target = body.x + distance
        for solid in self.solids:
            if solid.one_way:
                continue
            if body.y < solid.top and body.y + body.height > solid.bottom:
                if distance > 0 and body.x + body.width <= solid.left:
                    if target + body.width >= solid.left:
                        target = min(target, solid.left - body.width)
                elif distance < 0 and body.x >= solid.right:
                    if target <= solid.right:
                        target = max(target, solid.right)
        body.x = target

    def move_y(self, body, distance, ignored=()):
        target = body.y + distance
        landed = False
        hit = False
        for solid in self.solids:
            if solid in ignored:
                continue
            if body.x < solid.right and body.x + body.width > solid.left:
                if distance < 0 and body.y >= solid.top and target <= solid.top:
                    target = max(target, solid.top)
                    landed = hit = True
                elif (not solid.one_way and distance > 0 and body.y + body.height <= solid.bottom
                      and target + body.height >= solid.bottom):
                    target = min(target, solid.bottom - body.height)
                    hit = True
        body.y = target
        return landed, hit
