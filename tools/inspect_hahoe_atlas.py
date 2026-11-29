"""Read-only PNG inspection; write cell/pivot metadata, never modify raster assets."""
from pathlib import Path
import json
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]/'Sprite_sheet/Monster/mid/hahoe_detail_demo_v1'


def main():
    result={}
    for name,standing in (('motion',0),('slash',0),('downslash',11),('reactions',7),('draw',15),('sweep',15)):
        image=Image.open(ROOT/(name+'.png')).convert('RGBA')
        width,height=image.size
        frames=[]
        rows=4 if name in ('draw','sweep') else 3
        for i in range(4*rows):
            l,r=round(i%4*width/4),round((i%4+1)*width/4)
            t,b=round(i//4*height/rows),round((i//4+1)*height/rows)
            alpha=image.getchannel('A').crop((l,t,r,b)).point(lambda a:255 if a>180 else 0)
            box=alpha.getbbox()
            assert box,(name,i)
            # Lowest opaque row is a stable floor anchor; fixed x avoids sword-dependent jitter.
            frames.append({'cell':[l,t,r-l,b-t],'foot':box[3], 'content':list(box)})
        ref=frames[standing]['content']
        result[name]={'size':[width,height],'body_height':ref[3]-ref[1], 'frames':frames}
    (ROOT/'atlas.json').write_text(json.dumps(result,indent=2),encoding='utf-8')


if __name__=='__main__':main()
