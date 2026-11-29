"""캔버스 아래쪽을 기준으로 발을 고정하고 상체의 기울기와 호흡을 보간한다."""
from math import sin


# 주기 속도, 상체 좌우 움직임, 호흡 높이, 공중 상하 폭 (월드 단위)
MOTION = {
    'spirit': (1.7, 2.8, 1.0, 4.5),
    'traveler': (2.3, 1.7, 1.3, 0),
    'cook': (2.8, 2.8, 1.6, 0),
    'merchant': (1.45, 1.5, 1.8, 0),
}


def draw(game,key,image,src,x,bottom,width,height):
    sx,sy,sw,sh = src
    speed, lean, breath, lift = MOTION[key]
    phase = (game.elapsed-game.room_started_at)*speed
    zoom = game.camera.zoom
    bottom += zoom*lift*sin(phase)
    height += zoom*breath*sin(phase*1.3)
    # 그림의 하단과 상단을 연속적으로 연결해 옷자락·상체에 서로 다른 움직임을 준다.
    for band in range(12):
        start,end = band*sh//12,(band+1)*sh//12
        low,high = round(bottom+height*start/sh),round(bottom+height*end/sh)
        weight = ((start+end)/(2*sh))**2
        dx = zoom*lean*sin(phase)*weight
        image.clip_draw(sx,sy+start,sw,end-start,round(x+dx),(low+high)/2,width,high-low)
