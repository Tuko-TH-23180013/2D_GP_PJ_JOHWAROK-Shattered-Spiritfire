"""감투 장터 양쪽에서 공유하는 솔기문."""
from pathlib import Path
from dataclasses import dataclass

from map_route import ROOMS
from settings import WINDOW_WIDTH, WINDOW_HEIGHT


def is_market(index):
    return 0 <= index < len(ROOMS) and ROOMS[index].category in ('save','shop')


@dataclass
class Crossing:
    target: int
    elapsed: float = 0
    arrived: bool = False

    def update(self, game, dt):
        self.elapsed += dt
        if not self.arrived and self.elapsed >= .32:
            self.elapsed = .32  # 한 프레임 전체를 덮은 상태에서 방 교체
            left_market = is_market(game.room_index)
            game.gear.bank_drops(game.rewards)
            game.enter_room(self.target,game.player.hp,game.player.weapon,play_intro=True)
            self.arrived = True
            game.market_arrival = left_market
            game.crossing = self
        elif self.elapsed >= .74:
            game.crossing = None

    def draw(self, game):
        from pico2d import pico2d as p
        progress = (1-(self.elapsed-.32)/.42) if self.arrived else self.elapsed/.32
        t = max(0,min(1,progress))
        span = round(WINDOW_WIDTH/2*t*t*(3-2*t))
        if not span:
            return
        # 같은 솔기문의 남색 자수 천 조각 두 폭이 양쪽에서 만난다.
        image = game.visuals.market_gate
        sw,sh = round(image.w*.075),round(image.h*.32)
        for side,x in enumerate((span-WINDOW_WIDTH/4, WINDOW_WIDTH*1.25-span)):
            image.clip_draw(round(image.w*(.15+side*.11)),round(image.h*.18),sw,sh,
                            x,WINDOW_HEIGHT/2,WINDOW_WIDTH/2,WINDOW_HEIGHT)
        for edge in (span,WINDOW_WIDTH-span):
            p.draw_line(edge,0,edge,WINDOW_HEIGHT,180,142,82)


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
