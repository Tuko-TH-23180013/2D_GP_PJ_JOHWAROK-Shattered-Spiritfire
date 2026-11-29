"""Read-only alpha inspection. Store visible crop rectangles, never edit the PNG."""
from pathlib import Path
import json
from PIL import Image
root=Path(__file__).resolve().parents[1]/'Sprite_sheet/Monster/mid/hahoe_fx_v2'
image=Image.open(root/'effects.png').convert('RGBA');w,h=image.size
rows=[]
for row in range(6):
    frames=[]
    for col in range(6):
        l,r=round(col*w/6),round((col+1)*w/6)
        t,b=round(row*h/6),round((row+1)*h/6)
        bounds=image.getchannel('A').crop((l,t,r,b)).point(lambda a:255 if a>=96 else 0).getbbox()
        assert bounds,(row,col)
        x0,y0,x1,y1=bounds
        frames.append([l+x0,t+y0,x1-x0,y1-y0])
    rows.append(frames)
(root/'atlas.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
