"""Read-only alpha inspection for eight narrative props; only metadata is written."""
from pathlib import Path
import json
from PIL import Image
root=Path(__file__).resolve().parents[1]/'Sprite_sheet/Environment/guard_aftermath_v1'
im=Image.open(root/'props.png').convert('RGBA');w,h=im.size
frames=[]
for i in range(8):
    l,r=round(i%4*w/4),round((i%4+1)*w/4)
    t,b=round(i//4*h/2),round((i//4+1)*h/2)
    box=im.getchannel('A').crop((l,t,r,b)).point(lambda a:255 if a>=128 else 0).getbbox()
    assert box,i
    x0,y0,x1,y1=box
    frames.append([l+x0,t+y0,x1-x0,y1-y0])
(root/'atlas.json').write_text(json.dumps({'size':[w,h],'frames':frames},indent=2),encoding='utf-8')
