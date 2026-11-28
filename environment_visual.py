"""장승마을 공통 데모 배경/재질/소품. 충돌과 진행 상태는 변경하지 않는다."""
from dataclasses import dataclass
from pathlib import Path
import json
from math import floor,ceil

ROOT=Path(__file__).resolve().parent/'Sprite_sheet'/'Environment'/'village_demo_v1'
PROPS=json.loads((ROOT/'atlas.json').read_text(encoding='utf-8'))['props']


@dataclass(frozen=True)
class Style:
    cap: int
    fill: int
    props: tuple
    tint: tuple
    edge: tuple


STYLES={
    'courtyard':Style(0,3,(8,5,6),(205,220,245),(146,167,169)),
    'pottery':Style(0,3,(0,1,0,5),(235,214,207),(172,157,138)),
    'market':Style(1,4,(2,0,3,2),(232,208,224),(175,145,115)),
    'sanctuary':Style(6,3,(7,6,5),(240,223,201),(183,172,149)),
    'granary':Style(1,4,(3,3,2),(211,200,187),(171,141,107)),
    'forest':Style(2,8,(4,5,4,5),(174,223,208),(140,176,127)),
    'shrine':Style(6,3,(6,8,6,5),(208,200,239),(162,158,181)),
}


def enabled(room):
    return room.category in ('normal','save') and room.art_theme in STYLES


def decorations(room):
    """Deterministic support-aligned props, kept clear of spawn and reward portal."""
    if not enabled(room):return ()
    if room.category=='save':
        return ((7,640,100,200),(6,350,100,95),(6,900,100,95),(5,210,100,40))
    style=STYLES[room.art_theme]
    result=[]
    supports=[(0,room.width,100)]+[(s.left,s.right,s.top) for s in room.platforms]
    sizes={0:66,1:120,2:155,3:85,4:210,5:36,6:100,8:125}
    for i,(left,right,y) in enumerate(supports):
        if right-left<180:continue
        for j,x in enumerate((left+80,right-80) if right-left>650 else ((left+right)/2,)):
            if abs(x-room.exit_position[0])<270 and abs(y-room.exit_position[1])<210:continue
            if abs(x-room.start_position[0])<120 and abs(y-room.start_position[1])<150:continue
            index=style.props[(i+j)%len(style.props)]
            result.append((index,x,y,sizes[index]))
    return tuple(result)


def visible(rect,camera):
    left,bottom,right,top=rect
    return (right>camera.x and left<camera.x+camera.visible_width and
            camera.screen_point(0,top)[1]>=0 and camera.screen_point(0,bottom)[1]<=720)


class EnvironmentVisual:
    def __init__(self):
        from pico2d import pico2d as p2d
        import sdl2
        self.background=p2d.load_image(str(ROOT/'background.png'))
        self.tiles=p2d.load_image(str(ROOT/'tiles.png'))
        self.props=p2d.load_image(str(ROOT/'props.png'))
        for image in (self.background,self.tiles,self.props):
            sdl2.SDL_SetTextureScaleMode(image.texture,sdl2.SDL_ScaleModeNearest)

    def draw_background(self,room,camera):
        import sdl2
        style=STYLES[room.art_theme]
        sdl2.SDL_SetTextureColorMod(self.background.texture,*style.tint)
        width=1600
        height=width*self.background.h/self.background.w
        offset=camera.x*.16
        # Alternating mirror makes the image edges meet without a hard seam.
        for i in range(floor(offset/width),ceil((offset+1280)/width)):
            self.background.clip_composite_draw(0,0,self.background.w,self.background.h,0,
                'h' if i%2 else '',i*width-offset+width/2,390-camera.y*.06,width,height)

    def draw_props(self,room,camera):
        import sdl2
        for index,x,y,height in decorations(room):
            sx,sy,w,h=PROPS['frames'][index]['content']
            width=height*w/h
            if not visible((x-width/2,y,x+width/2,y+height),camera):continue
            # Background decorations are quieter than actors and telegraphs.
            tint=(225,213,195) if room.category=='save' else (153,163,173)
            sdl2.SDL_SetTextureColorMod(self.props.texture,*tint)
            self.props.clip_draw(sx,PROPS['size'][1]-sy-h,w,h,
                *camera.screen_point(x,y+height/2),width*camera.zoom,height*camera.zoom)

    def tile(self,index,left,bottom,width,height,camera,top_strip=False):
        col,row=index%3,index//3
        x0,x1=col*self.tiles.w//3,(col+1)*self.tiles.w//3
        y0,y1=row*self.tiles.h//3,(row+1)*self.tiles.h//3
        sw=max(1,round((x1-x0)*width/96))
        sh=max(1,round((y1-y0)*height/96))
        sy=self.tiles.h-y0-sh if top_strip else self.tiles.h-y1
        self.tiles.clip_draw(x0,sy,sw,sh,*camera.screen_point(left+width/2,bottom+height/2),
                            width*camera.zoom,height*camera.zoom)

    def draw_terrain(self,room,world,camera):
        from pico2d import pico2d as p2d
        style=STYLES[room.art_theme]
        for s in world.solids:
            if not visible((s.left,s.bottom,s.right,s.top),camera):continue
            # Room boundaries remain physical; trim is only on reachable surfaces.
            cap=min(24,s.top-s.bottom)
            start=s.left+max(0,floor((camera.x-s.left)/96))*96
            end=min(s.right,camera.x+camera.visible_width)
            for col in range(max(0,ceil((end-start)/96))):
                x=start+col*96
                w=min(96,s.right-x)
                if w<=0:continue
                self.tile(style.cap,x,s.top-cap,w,cap,camera,True)
                low=max(s.bottom,100+camera.y-camera.ground_screen_y/camera.zoom-96)
                y=s.top-cap
                while y>low:
                    h=min(96,y-s.bottom)
                    if h<=0:break
                    self.tile(style.fill,x,y-h,w,h,camera)
                    y-=h
            if s.one_way or (s.left>=0 and s.right<=room.width and s.top<room.height):
                p2d.draw_rectangle(*camera.screen_rect(s.left,s.top-1.5,s.right,s.top),*style.edge,filled=True)
