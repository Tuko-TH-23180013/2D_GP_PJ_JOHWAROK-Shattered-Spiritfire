"""실제 이동 위치를 기록하는 대시 잔상. 렌더러에서 물리를 변경하지 않는다."""
from dataclasses import dataclass
from motion_visual import geometry, facing

LIFETIME = .14
SAMPLE_INTERVAL = .025
COLORS = {'basic':(95,205,255),'giant':(255,190,75)}


@dataclass(frozen=True)
class Ghost:
    born: float
    weapon: str
    facing: int
    rect: tuple
    center: tuple
    scale: float


class DashTrail:
    def __init__(self):
        self.clock = 0
        self.last_sample = -1
        self.ghosts = []

    def update(self,player,animation,dt,previous_x):
        self.clock += dt
        self.ghosts = [g for g in self.ghosts if self.clock-g.born < LIFETIME]
        if player.hp <= 0:
            self.ghosts.clear()
            return
        if (player.dash_remaining <= 1e-9 or abs(player.x-previous_x) < .01
                or self.clock-self.last_sample < SAMPLE_INTERVAL):
            return
        self.last_sample = self.clock
        self.ghosts.append(Ghost(self.clock,player.weapon,facing(player),
            geometry(player,animation),(player.x+player.width/2,player.y+28*player.body_scale),
            player.body_scale))

    def opacity(self,ghost):
        return .32*max(0,1-(self.clock-ghost.born)/LIFETIME)
