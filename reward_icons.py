"""Demo relic icons; source PNG remains unchanged."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'Sprite_sheet'/'Items'/'reward_demo_v1'
ATLAS=json.loads((ROOT/'atlas.json').read_text(encoding='utf-8-sig'))['items']
KEYS=('fang','red_knot','talisman','iron_ring','weight','stone','guard_knot','mirror','bell')

RELICS = {'seed': (85, 75, 318, 376), 'gourd': (599, 33, 344, 443), 'leaf': (1116, 56, 368, 398), 'nail': (64, 538, 385, 446), 'arrow': (549, 562, 394, 424), 'bead': (1069, 528, 405, 465)}

def content(key):
    if key in RELICS:
        return RELICS[key]
    return ATLAS['frames'][KEYS.index(key)]['content']

def draw(images,key,x,y,size):
    image = images[1 if key in RELICS else 0]
    sx,sy,w,h = content(key)
    scale=size/max(w,h)
    image.clip_draw(sx,image.h-sy-h,w,h,x,y,w*scale,h*scale)
