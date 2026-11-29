"""Read-only alpha inspection: write alignment metadata, never modify the image."""
from pathlib import Path
import json
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]/'Sprite_sheet/Monster/mid/hahoe_intro_v1'
im=Image.open(ROOT/'intro.png').convert('RGBA')
frames=[]
for i in range(36):
    l,r=round(i%6*im.width/6),round((i%6+1)*im.width/6)
    t,b=round(i//6*im.height/6),round((i//6+1)*im.height/6)
    box=im.getchannel('A').crop((l,t,r,b)).point(lambda a:255 if a>=128 else 0).getbbox()
    assert box
    frames.append({'cell':[l,t,r-l,b-t],'foot':box[3],'height':box[3]-box[1]})
(ROOT/'atlas.json').write_text(json.dumps({'frames':frames,'body_height':max(f['height'] for f in frames)},indent=2),encoding='utf-8')
print('36 frames inspected',im.size)
