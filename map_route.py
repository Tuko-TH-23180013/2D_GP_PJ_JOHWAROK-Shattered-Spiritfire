"""4전투→상점→중간보스→4전투→메인보스. 배치는 시험값."""
from dataclasses import dataclass
from world import World, Rect
from monsters import Monster
from demo_bosses import Hahoe
from sacred_tree import SacredTree


@dataclass(frozen=True)
class Encounter:
    reward_x: float
    spawns: tuple


@dataclass(frozen=True)
class Room:
    name: str
    category: str
    width: int
    spawns: tuple = ()
    platforms: tuple = ()
    camera_zoom: float = 1.5  # 디테일 확인용 시험값. 보스 방은 별도 조정.
    encounters: tuple = ()
    sections: tuple = ()
    height: int = 720
    exit_position: tuple | None = None
    route: tuple = ()  # 실제 점프 검증과 길 안내용 경유 지점(플레이어 왼쪽 발 좌표).
    theme: tuple = (110,170,140)
    start_position: tuple = (100,100)
    art_theme: str = ''
    structures: tuple = ()  # Solid room ceilings and doorway headers.

    @property
    def regions(self):
        return self.sections or ((0, self.name),)

    @property
    def boss_entrance(self):
        x,y = self.exit_position or (self.width-130,100)
        return Rect(x,y,x+90,y+150)

    def region_at(self, x):
        return next((name for start, name in reversed(self.regions) if x >= start), self.name)

    def create_world(self):
        gate=self.boss_entrance
        # A raised ritual station needs support under offerings and its lantern too.
        altar=[]
        if self.category=='normal' and gate.bottom>100:
            altar=[Rect(max(0,gate.left-240),gate.bottom-20,
                        min(self.width,gate.right+50),gate.bottom,True)]
        world = World([Rect(0, 0, self.width, 100), Rect(-40, 0, 0, self.height),
                      Rect(self.width, 0, self.width + 40, self.height),
                      Rect(0, self.height, self.width, self.height+40), *self.platforms, *self.structures,*altar])
        world.height = self.height
        return world

    def create_enemies(self):
        return [Monster(kind, x, y) for kind, x, y in self.spawns]

    def create_boss(self):
        if self.category == 'mid':
            return Hahoe(1000)
        if self.category == 'main':
            return SacredTree((self.width - SacredTree.width) / 2, self.width)
        return None


def load_room(filename):
    import json
    from pathlib import Path
    data = json.loads((Path(__file__).resolve().parent / 'stages' / filename).read_text(encoding='utf-8'))
    zones = tuple(Encounter(z['reward_x'],tuple(tuple(s) for s in z['spawns']))
                  for z in data.get('encounters',()))
    return Room(name=data['name'],category=data['category'],width=data['width'],
                height=data.get('height',720),camera_zoom=data.get('camera_zoom',1.5),
                spawns=tuple(s for z in zones for s in z.spawns),
                platforms=tuple(Rect(*p) for p in data.get('platforms',())),
                encounters=zones,exit_position=tuple(data['exit_position']),
                route=tuple(tuple(p) for p in data.get('route',())),
                theme=tuple(data.get('theme',(110,170,140))),
                start_position=tuple(data.get('start_position',(100,100))),
                art_theme=data.get('art_theme',''),
                structures=tuple(Rect(*s) for s in data.get('structures',())),
                sections=((0,data['name']),))


ROOMS = tuple(load_room(name) for name in (
    '01_village_roofs.json','10_pottery_workshop.json','02_pottery_steps.json','08_market_courtyard.json',
    '04_sanctuary.json','12_hahoe_approach.json','03_hahoe_courtyard.json',
    '05_granary_lofts.json','11_ruined_cloister.json','06_forest_canopy.json','09_shrine_approach.json',
    '13_root_market.json','14_guardian_walk.json','07_guardian_shrine.json'))

