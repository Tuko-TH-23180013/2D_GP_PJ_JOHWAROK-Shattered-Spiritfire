"""Code-drawn demo ability particles. World-space snapshots; no combat effects."""
from dataclasses import dataclass
from math import sin, cos, pi

ENLARGE_LIFETIME = .72
BLINK_LIFETIME = .42
BLINK_TALISMANS = 5  # Per endpoint; demo paper charms, no damage/collision.

@dataclass
class CastEffect:
    kind: str
    start: tuple
    end: tuple
    scale: float
    weapon: str
    facing: int
    age: float = 0

    @property
    def lifetime(self):
        return ENLARGE_LIFETIME if self.kind=='enlarge' else BLINK_LIFETIME

def draw_effects(effects,camera):
    import sdl2
    from pico2d import pico2d as p2d
    sdl2.SDL_SetRenderDrawBlendMode(p2d.renderer,sdl2.SDL_BLENDMODE_BLEND)
    def block(x,y,w,h,color,alpha):
        sx,sy=camera.screen_point(x,y)
        rect=sdl2.SDL_Rect(round(sx),round(720-sy-h*camera.zoom),
                           max(1,round(w*camera.zoom)),max(1,round(h*camera.zoom)))
        sdl2.SDL_SetRenderDrawColor(p2d.renderer,*color,int(max(0,min(1,alpha))*255))
        sdl2.SDL_RenderFillRect(p2d.renderer,rect)
    try:
        for e in effects:
            t=e.age/e.lifetime
            x,y=e.end
            if e.kind=='blink':
                fade=(1-t)**2
                for endpoint,(cx,cy) in enumerate((e.start,e.end)):
                    radius=(26*(1-t) if endpoint==0 else 12+40*t)*e.scale
                    for i in range(32):
                        a=i*pi/16+t*2
                        color=(108,235,250) if i%3 else (182,137,255)
                        block(cx+cos(a)*radius,cy+38*e.scale+sin(a)*radius*1.6,
                              3*e.scale,5*e.scale,color,fade)
                    for i in range(12):
                        a=i*2.39996
                        r=(15+75*t)*e.scale
                        block(cx+cos(a)*r,cy+38*e.scale+sin(a)*r,
                              2*e.scale,6*e.scale,(183,250,255),fade*.8)
                    # Paper charms tumble outward at departure and orbit at arrival.
                    for i in range(BLINK_TALISMANS):
                        a=i*2*pi/BLINK_TALISMANS + (t*3 if endpoint else -t)
                        r=(30+55*t if endpoint==0 else 42+12*t)*e.scale
                        px=cx+cos(a)*r
                        py=cy+42*e.scale+sin(a)*r*.85+12*t
                        flutter=sin(t*18+i*2)
                        w=(7+abs(flutter)*5)*e.scale
                        h=23*e.scale
                        opacity=(1-t)**.8*.95
                        # A stepped slant gives each strip a fluttering pixel silhouette.
                        for row in range(5):
                            ox=(row-2)*flutter*1.6*e.scale
                            yy=py+row*h/5
                            block(px+ox-1,yy-1,w+2,h/5+1,(116,65,38),opacity)
                            block(px+ox,yy,w,h/5,(247,213,137),opacity)
                            block(px+ox+w*.48,yy+1,2*e.scale,h/5,(164,43,49),opacity)
                            if row in (1,3):
                                block(px+ox+1,yy+2,w-2,2*e.scale,(184,48,47),opacity)
                        block(px+flutter*3*e.scale,py+h,3*e.scale,3*e.scale,
                              (227,252,218),fade)
                # Only the actual collision-clipped segment emits connecting motes.
                for i in range(1,24):
                    u=i/24
                    sx=e.start[0]+(e.end[0]-e.start[0])*u
                    sy=e.start[1]+(e.end[1]-e.start[1])*u+38*e.scale
                    block(sx,sy+sin(i*1.8)*6,5,2,(111,207,240),max(0,1-4*t)*.5)
            if e.kind=='shrink':
                for i in range(18):
                    angle = i*2.39996
                    radius = (8+28*(1-t))*e.scale
                    px = x+cos(angle)*radius
                    py = y+(12+i%4*10)*(1-t)*e.scale+sin(angle)*5
                    block(px,py,5*(1-t)+1,3,(152,183,194),(1-t)*.8)
                    block(px+1,py+2,2,2,(227,219,185),1-t)
            if e.kind=='enlarge':
                # Layered stepped puffs rise and expand from the enlarged body.
                for i in range(24):
                    angle=i*2.39996
                    radius=(18+62*t)*(1+(i%3)*.12)*e.scale
                    px=x+cos(angle)*radius
                    py=y+12*e.scale+(i%4)*15*e.scale+sin(angle)*radius*.32+45*t
                    size=(9+i%5*2)*(1+.7*t)*e.scale
                    fade=(1-t)**1.5*.68
                    for ox,oy,k,c in ((0,0,1,(78,68,83)),(2,3,.8,(157,147,157)),
                                       (4,7,.48,(226,218,211))):
                        block(px-size/2+ox,py+oy,size*k,size*.65*k,c,fade)
                        block(px-size*.3+ox,py-size*.12+oy,size*.6*k,size*.9*k,c,fade*.8)
                for i in range(24):
                    a=i*pi/12
                    block(x+cos(a)*(20+95*t)*e.scale,y+4+sin(a)*8,4,3,
                          (255,207,131),max(0,1-3*t))
    finally:
        sdl2.SDL_SetRenderDrawBlendMode(p2d.renderer,sdl2.SDL_BLENDMODE_NONE)
