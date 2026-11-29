"""Demo relic icons; source PNG remains unchanged."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'Sprite_sheet'/'Items'/'reward_demo_v1'
ATLAS=json.loads((ROOT/'atlas.json').read_text(encoding='utf-8-sig'))['items']
KEYS=('fang','red_knot','talisman','iron_ring','weight','stone','guard_knot','mirror','bell')

# 7×7 픽셀 유물 문양. 팔레트의 1은 테두리, 2는 바탕, 3은 하이라이트.
RELICS = {
    'seed': ('473b28 a57c45 e7cc86', ('0000030','0000320','0012110','0123321','0122221','0012210','0001100')),
    'gourd': ('563421 be873d f5d598', ('0001100','0012310','0002100','0012310','0123321','0122221','0011110')),
    'leaf': ('25493c 68a96c cfe9a3', ('0000011','0001231','0012321','0123210','0122100','0111000','0100000')),
    'nail': ('353146 9395a5 eddbbf', ('0001110','0013321','0001210','0012100','0121000','0110000','0100000')),
    'arrow': ('343548 8295ab c4dcdf', ('0001000','0013100','0123210','1232221','1112111','0002100','0001000')),
    'bead': ('5b293e b95068 f8b897', ('0001000','0012100','0123321','1232221','1222221','0122210','0011100')),
}

def draw(image,key,x,y,size):
    if key in RELICS:
        from pico2d import pico2d as p
        palette,rows = RELICS[key]
        colors = [tuple(bytes.fromhex(c)) for c in palette.split()]
        unit = size/7
        for row,line in enumerate(rows):
            for col,ink in enumerate(line):
                if ink!='0':
                    left,bottom = x+(col-3.5)*unit,y+(2.5-row)*unit
                    p.draw_rectangle(round(left),round(bottom),round(left+unit),round(bottom+unit),
                                     *colors[int(ink)-1],filled=True)
        return
    sx,sy,w,h=ATLAS['frames'][KEYS.index(key)]['content']
    scale=size/max(w,h)
    image.clip_draw(sx,image.h-sy-h,w,h,x,y,w*scale,h*scale)
