"""감투 장터 양쪽에서 공유하는 솔기문."""
from pathlib import Path

from map_route import ROOMS


def is_market(index):
    return 0 <= index < len(ROOMS) and ROOMS[index].category in ('save','shop')


def draw(game,x,bottom,openness):
    from pico2d import pico2d as p
    if not hasattr(game.visuals,'market_gate'):
        game.visuals.market_gate = p.load_image(str(Path(__file__).parent/'Ui'/'Shop'/'seam_gate.png'))
    image = game.visuals.market_gate
    cell = image.w//2
    height = 166*game.camera.zoom
    position = game.camera.screen_point(x,bottom+83)
    def panel(index):
        image.clip_draw(index*cell,0,cell,image.h,*position,height*cell/image.h,height)
    if openness < 1:
        panel(0)
    if openness:
        image.opacify(openness)
        try:
            panel(1)
        finally:
            image.opacify(1)
