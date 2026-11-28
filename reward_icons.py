"""Demo relic icons; source PNG remains unchanged."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'Sprite_sheet'/'Items'/'reward_demo_v1'
ATLAS=json.loads((ROOT/'atlas.json').read_text(encoding='utf-8-sig'))['items']
KEYS=('fang','red_knot','talisman','iron_ring','weight','stone','guard_knot','mirror','bell')

def draw(image,key,x,y,size):
    sx,sy,w,h=ATLAS['frames'][KEYS.index(key)]['content']
    scale=size/max(w,h)
    image.clip_draw(sx,image.h-sy-h,w,h,x,y,w*scale,h*scale)
