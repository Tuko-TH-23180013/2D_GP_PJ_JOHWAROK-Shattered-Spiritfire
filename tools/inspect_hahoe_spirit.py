"""Inspect alpha only; write sprite metadata without editing raster images."""
from pathlib import Path
import json
from PIL import Image
root=Path(__file__).resolve().parents[1]/'Sprite_sheet/Monster/mid/hahoe_spirit_v1'
im=Image.open(root/'spirit.png').convert('RGBA');w,h=im.size
frames=[]
for i in range(32):
    l,r=round(i%8*w/8),round((i%8+1)*w/8)
    t,b=round(i//8*h/4),round((i//8+1)*h/4)
    box=im.getchannel('A').crop((l,t,r,b)).point(lambda a:255 if a>180 else 0).getbbox()
    assert box,i
    frames.append({'cell':[l,t,r-l,b-t],'foot':box[3],'content':list(box)})
ref=frames[0]['content']
(root/'atlas.json').write_text(json.dumps({'spirit':{'path':'../hahoe_spirit_v1/spirit.png','size':[w,h],'body_height':ref[3]-ref[1],'frames':frames}},indent=2),encoding='utf-8')
