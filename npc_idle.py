"""캔버스 아래쪽을 기준으로 발을 고정하고 상체의 기울기와 호흡을 보간한다."""
from math import sin
from npc_dialogue import CAST
from settings import WINDOW_WIDTH


FIRST_LINE = {'spirit': 2.5, 'traveler': 6.5, 'cook': 2.5, 'merchant': 6.5, 'smith': 4.5, 'keeper': 4.0}
INTERVAL = 8.0
VISIBLE = 2.8


def idle_line(key, elapsed):
    elapsed -= FIRST_LINE[key]
    if elapsed < 0 or elapsed % INTERVAL >= VISIBLE:
        return None
    lines = CAST[key]['idle']
    return lines[int(elapsed // INTERVAL) % len(lines)]


def labels(game,key,x,head,prompt=None):
    if (getattr(game,"archive_open",False) or game.life or game.talking_to or game.departure_open or game.shop_menu
            or game.pause.state or game.gear.open or game.gear.menu.progress
            or not 0 <= x <= WINDOW_WIDTH):
        return
    line = idle_line(key,game.elapsed-game.room_started_at)
    from pico2d import pico2d as p
    hud = game.visuals.hud
    y = min(650,round(head+22))
    if prompt:
        # 화면 안쪽의 어깨 옆에 키를 두어 대사 표시 여부와 관계없이 위치를 유지한다.
        side = 1 if x < WINDOW_WIDTH/2 else -1
        hud.interact(x+side*112,y-39,prompt,"Talk")
    if not line:
        return
    glyphs = hud.text_cache.get(hud.small,line)
    half = glyphs.w / (2*hud.small.raster_scale) + 10
    center = max(half+3,min(WINDOW_WIDTH-half-3,x))
    border = (164,139,106)
    p.draw_rectangle(center-half,y-13,center+half,y+13,25,25,38,filled=True)
    p.draw_rectangle(center-half,y-13,center+half,y+13,*border)
    tip = max(center-half+7,min(center+half-7,x))
    p.draw_line(tip-4,y-13,tip,y-18,*border)
    p.draw_line(tip,y-18,tip+4,y-13,*border)
    hud.text(center,y,line,font=hud.small,centered=True)


MOTION = {
    'keeper': (1.4,.6,0),
    'smith': (1.6,.8,0),
    'spirit': (1.6, 0, 2.4),
    'traveler': (1.7, .55, 0),
    'cook': (2.0, .85, 0),
    'merchant': (1.35, .65, 0),
}


def draw(game,key,image,src,x,bottom,width,height):
    speed, breath, lift = MOTION[key]
    phase = (game.elapsed-game.room_started_at)*speed
    wave = sin(phase)
    height += game.camera.zoom*breath*wave
    bottom += game.camera.zoom*lift*wave
    image.clip_draw(*src,x,bottom+height/2,width,height)
