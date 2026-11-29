"""감투 매듭문에서 펼치는 출정 지도."""
from pathlib import Path
from dataclasses import dataclass

from pico2d import pico2d as p
import sdl2
from gamtu import PASSAGE
from reward_chest_ui import inside

ROOT = Path(__file__).resolve().parent / 'Ui' / 'Departure'


@dataclass(frozen=True)
class Destination:
    name: str
    english: str
    icon: str
    entrance: int
    x: int
    y: int

    @property
    def bounds(self):
        return self.x-78, self.y-64, self.x+78, self.y+65


REGIONS = (Destination('장승마을', 'Jangseung Village', 'village', PASSAGE, 640, 360),)


def update(game):
    if sdl2.SDLK_ESCAPE in game.inputs.pressed:
        game.departure_open = False
        return
    for point in game.inputs.clicks:
        for region in REGIONS:
            if inside(point, region.bounds):
                game.enter_room(region.entrance, hp=game.player.hp, weapon=game.player.weapon)
                return


def draw(game, images):
    def texture(name):
        if name not in images:
            images[name] = p.load_image(str(ROOT / (name + '.png')))
        return images[name]

    texture('map').draw(640, 360, 950, 535)
    hud = game.visuals.hud
    ink = (54, 38, 31)
    hud.text(640, 560, '출정 지도', 'Departure map', centered=True, color=ink, font=hud.title)
    for region in REGIONS:
        hover = inside(game.inputs.mouse, region.bounds)
        size = 103 if hover else 94
        texture(region.icon).draw(region.x, region.y+12, size, size)
        hud.text(region.x, region.y-52, region.name, region.english, centered=True,
                 color=(135, 40, 27) if hover else ink, font=hud.title)
    hud.text(640, 145, '마을 선택으로 출정   ·   ESC 접기', 'Select a village   ·   ESC Back',
             centered=True, color=ink)
