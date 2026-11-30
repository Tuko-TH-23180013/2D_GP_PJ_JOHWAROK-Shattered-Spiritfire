"""장승마을 공통 데모 배경/재질/소품. 충돌과 진행 상태는 변경하지 않는다."""
from dataclasses import dataclass
from pathlib import Path
import json
from math import floor,ceil

ROOT=Path(__file__).resolve().parent/'Sprite_sheet'/'Environment'/'village_demo_v1'
PROPS=json.loads((ROOT/'atlas.json').read_text(encoding='utf-8'))['props']
ROUTE_ROOT=ROOT.parent/'route_demo_v2'
POTTERY_ROOT=ROOT.parent/'pottery_rooms_demo_v1'
EXPANDED_ROOT=ROOT.parent/'expanded_route_demo_v1'
ROUTE_PROPS=json.loads((ROUTE_ROOT/'atlas.json').read_text(encoding='utf-8'))['props']


@dataclass(frozen=True)
class Style:
    cap: int
    fill: int
    props: tuple
    tint: tuple
    edge: tuple


STYLES={
    'hahoe_approach':Style(1,3,(),(150,160,185),(110,130,145)),
    'hahoe_arena':Style(1,3,(),(145,150,175),(105,125,140)),
    'workshop':Style(1,3,(0,5),(235,214,207),(172,157,138)),
    'cloister':Style(1,8,(13,14,15),(195,205,220),(140,159,149)),
    'courtyard':Style(0,3,(9,10,5),(205,220,245),(146,167,169)),
    'pottery':Style(0,3,(0,5),(235,214,207),(172,157,138)),
    'market':Style(1,4,(11,12,11),(232,208,224),(175,145,115)),
    'sanctuary':Style(6,3,(7,6,5),(240,223,201),(183,172,149)),
    'granary':Style(1,4,(3,13,3,13),(211,200,187),(171,141,107)),
    'forest':Style(2,8,(14,15,5),(174,223,208),(140,176,127)),
    'shrine':Style(6,8,(16,17,15),(208,200,239),(162,158,181)),
}


GUARDIAN_PLATES = {'guardian_walk':'approach.png', 'guardian_heart':'arena.png'}


def enabled(room):
    return room.category in ('normal','save','shop','passage','approach','mid','main') and (room.art_theme in STYLES or room.art_theme in GUARDIAN_PLATES)


def decorations(room):
    """Deterministic support-aligned props, kept clear of spawn and reward portal."""
    if not enabled(room):return ()
    if room.category in ('passage','mid'):return ()
    if room.art_theme in GUARDIAN_PLATES:return ()
    if room.category=='main':
        return ((17,65,100,74),(16,room.width-78,100,148))
    if room.category=='save':
        return ((7,640,100,200),(6,350,100,95),(6,900,100,95),(5,210,100,40))
    style=STYLES[room.art_theme]
    result=[]
    supports=[(0,room.width,100)]+[(s.left,s.right,s.top) for s in room.platforms]
    sizes={0:66,1:120,2:155,3:85,4:210,5:36,6:100,8:125,
           9:95,10:145,11:105,12:180,13:190,14:200,15:150,16:210,17:80}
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
        self.backgrounds={}
        from hahoe_precinct import ROOT as HAHOE_ROOT
        self.court_wall=p2d.load_image(str(HAHOE_ROOT/'court_wall.png'))
        sdl2.SDL_SetTextureScaleMode(self.court_wall.texture,sdl2.SDL_ScaleModeNearest)
        for theme,file in (('hahoe_approach','approach.png'),('hahoe_arena','arena.png')):
            self.backgrounds[theme]=p2d.load_image(str(HAHOE_ROOT/file))
            sdl2.SDL_SetTextureScaleMode(self.backgrounds[theme].texture,sdl2.SDL_ScaleModeNearest)
        self.tiles=p2d.load_image(str(ROOT/'tiles.png'))
        self.props=p2d.load_image(str(ROOT/'props.png'))
        from guard_aftermath import ROOT as TRACES_ROOT
        self.guard_traces=p2d.load_image(str(TRACES_ROOT/'props.png'))
        sdl2.SDL_SetTextureScaleMode(self.guard_traces.texture,sdl2.SDL_ScaleModeNearest)
        self.route_props=p2d.load_image(str(ROUTE_ROOT/'props.png'))
        for image in (self.tiles,self.props,self.route_props):
            sdl2.SDL_SetTextureScaleMode(image.texture,sdl2.SDL_ScaleModeNearest)

    def draw_background(self,room,camera):
        import sdl2
        from pico2d import pico2d as p2d
        if room.art_theme not in self.backgrounds:
            path=(ROOT.parent/'guardian_precinct'/GUARDIAN_PLATES[room.art_theme] if room.art_theme in GUARDIAN_PLATES else
                  POTTERY_ROOT/'background.png' if room.art_theme=='workshop' else
                  EXPANDED_ROOT/(room.art_theme+'.png') if room.art_theme in ('pottery','cloister') else
                  ROUTE_ROOT/(room.art_theme+'.png'))
            image=p2d.load_image(str(path))
            sdl2.SDL_SetTextureScaleMode(image.texture,sdl2.SDL_ScaleModeNearest)
            self.backgrounds[room.art_theme]=image
        image=self.backgrounds[room.art_theme]
        if room.art_theme in GUARDIAN_PLATES:
            # Both paintings place the walking surface at 73% from the top.
            width = room.width if room.category=='approach' else room.width+220
            height = 740
            sdl2.SDL_SetTextureColorMod(image.texture, 169, 178, 195)
            image.draw(*camera.screen_point(room.width/2,100+.23*height),
                       width*camera.zoom,height*camera.zoom)
            return
        if room.art_theme in ('hahoe_approach','hahoe_arena'):
            crop=round(image.h*(.10 if room.category=='passage' else .18))
            image.clip_draw(0,crop,image.w,image.h-crop,*camera.screen_point(room.width/2,410),
                            room.width*camera.zoom,620*camera.zoom)
            return
        if room.art_theme in ('pottery','workshop','cloister'):
            # Fixed to collision space, not a sliding parallax backdrop.
            p2d.draw_rectangle(0,0,1280,720,12,15,23,filled=True)
            if room.art_theme=='workshop':
                image.clip_draw(0,0,round(image.w*.35),image.h,
                    *camera.screen_point(room.width/2,328),room.width*camera.zoom,600*camera.zoom)
            else:
                height=780 if room.art_theme=='cloister' else 600
                image.draw(*camera.screen_point(room.width/2,28+height/2),room.width*camera.zoom,height*camera.zoom)
            return
        width=1600
        height=max(900,width*image.h/image.w)
        progress=max(0,min(1,camera.x/max(1,room.width-camera.visible_width)))
        # One unique scene, limited pan; no repeated waterwheels or sacred trees.
        x=width/2-(width-1280)*progress
        vertical=min(height-720,max(0,camera.y*.08))
        image.draw(x,height/2-vertical,width,height)

    def draw_props(self,room,camera,gust=0.):
        import sdl2
        if room.art_theme in GUARDIAN_PLATES:return
        if room.art_theme=='hahoe_arena':
            gate=room.boss_entrance
            # 담장 끝을 문턱 아래까지 겹쳐 하나의 기단처럼 보이게 한다.
            right=(gate.left+gate.right)/2+36
            width=420
            height=width*self.court_wall.h/self.court_wall.w
            if visible((right-width,gate.bottom,right,gate.bottom+height),camera):
                self.court_wall.draw(*camera.screen_point(right-width/2,gate.bottom-7+height/2),
                                     width*camera.zoom,height*camera.zoom)
        from guard_aftermath import draw as draw_traces
        draw_traces(self.guard_traces,room,camera,gust)
        for index,x,y,height in decorations(room):
            sheet=ROUTE_PROPS if index>=9 else PROPS
            image=self.route_props if index>=9 else self.props
            sx,sy,w,h=sheet['frames'][index-9 if index>=9 else index]['content']
            width=height*w/h
            if not visible((x-width/2,y,x+width/2,y+height),camera):continue
            # Background decorations are quieter than actors and telegraphs.
            tint=(225,213,195) if room.category=='save' else (153,163,173)
            sdl2.SDL_SetTextureColorMod(image.texture,*tint)
            image.clip_draw(sx,sheet['size'][1]-sy-h,w,h,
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
        if room.art_theme in GUARDIAN_PLATES:return
        style=STYLES[room.art_theme]
        for s in world.solids:
            if room.category=='main' and s.one_way and s not in room.platforms:
                continue  # Moving limbs supply their own bark artwork.
            if not visible((s.left,s.bottom,s.right,s.top),camera):continue
            if s in room.structures:
                p2d.draw_rectangle(*camera.screen_rect(s.left,s.bottom,s.right,s.top),20,20,28,filled=True)
                start=max(s.left,s.left+floor((camera.x-s.left)/96)*96)
                end=min(s.right,camera.x+camera.visible_width)
                for col in range(max(0,ceil((end-start)/96))):
                    x=start+col*96
                    self.tile(4,x,s.bottom,min(96,s.right-x),32,camera)
                if s.right-s.left<=80:
                    # Exposed doorway posts must read as timber, not a black hanging rectangle.
                    y=max(s.bottom,100+camera.y-camera.ground_screen_y/camera.zoom)
                    top=min(s.top,100+camera.y+(720-camera.ground_screen_y)/camera.zoom)
                    while y<top:
                        h=min(96,top-y)
                        self.tile(4,s.left,y,s.right-s.left,h,camera)
                        y+=h
                p2d.draw_rectangle(*camera.screen_rect(s.left,s.bottom,s.right,s.bottom+2),104,86,71,filled=True)
                continue
            # Room boundaries remain physical; trim is only on reachable surfaces.
            cap=min(24,s.top-s.bottom)
            start=s.left+max(0,floor((camera.x-s.left)/96))*96
            end=min(s.right,camera.x+camera.visible_width)
            for col in range(max(0,ceil((end-start)/96))):
                x=start+col*96
                w=min(96,s.right-x)
                if w<=0:continue
                cap_tile=(2 if room.art_theme=='shrine' else 1 if room.art_theme=='pottery' else style.cap) if s.one_way else style.cap
                self.tile(cap_tile,x,s.top-cap,w,cap,camera,True)
                low=max(s.bottom,100+camera.y-camera.ground_screen_y/camera.zoom-96)
                y=s.top-cap
                while y>low:
                    h=min(96,y-s.bottom)
                    if h<=0:break
                    self.tile(style.fill,x,y-h,w,h,camera)
                    y-=h
            if s.one_way or (s.left>=0 and s.right<=room.width and s.top<room.height):
                p2d.draw_rectangle(*camera.screen_rect(s.left,s.top-1.5,s.right,s.top),*style.edge,filled=True)
