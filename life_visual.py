"""사망/부활 데모 상태와 시트 좌표. 시간은 조정 가능한 시험값."""
from dataclasses import dataclass
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent/'Sprite_sheet'/'Hero_life_demo_v1'
ATLAS = json.loads((ROOT/'atlas.json').read_text(encoding='utf-8'))
DEATH_SECONDS = 1.0
REVIVE_SECONDS = 1.2


@dataclass
class LifeVisual:
    state: str
    weapon: str
    facing: int
    x: float
    y: float
    can_revive: bool = False
    age: float = 0
    vy: float = 0
    width: float = 36
    height: float = 56
    items: tuple = ()
    inscriptions: tuple = ()

    @property
    def frame(self):
        if self.state == 'dead':
            return 4
        if self.state == 'dying':
            return min(4,int(self.age/DEATH_SECONDS*5))
        return (4,5,6,7,8)[min(4,int(self.age/REVIVE_SECONDS*5))]

    def update(self, dt, world):
        self.age += dt
        if self.state in ('dying','dead'):
            # Drop the remains onto real platforms; never freeze a club in midair.
            remaining=dt
            while remaining>1e-9:
                step=min(remaining,1/120)
                remaining-=step
                self.vy=max(-900,self.vy-1800*step)
                if world.move_y(self,self.vy*step)[0]:
                    self.vy=0


def draw(images, cue, camera):
    f=ATLAS[cue.weapon+'_life']['frames'][cue.frame]
    x,y,w,h=f['cell']
    # Cell-centred placement; baseline tracks the physical resting place.
    scale=82/(270 if cue.weapon=='basic' else 260)
    baseline=f['foot'][1]-y
    image=images[cue.weapon]
    image.clip_composite_draw(x,ATLAS[cue.weapon+'_life']['size'][1]-y-h,w,h,0,
        'h' if cue.facing<0 else '',
        *camera.screen_point(cue.x+cue.width/2,cue.y+(baseline-h/2)*scale),
        w*scale*camera.zoom,h*scale*camera.zoom)
