"""Code-drawn demo ability particles. World-space snapshots; no combat effects."""
from dataclasses import dataclass
from math import sin, cos, pi

ENLARGE_LIFETIME = .72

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
        return ENLARGE_LIFETIME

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
