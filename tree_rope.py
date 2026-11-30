"""Draw the sacred tree's weathered braid along its changing tension curve."""
from ctypes import c_int
from math import hypot, sin, pi
import sdl2
from pico2d import pico2d as canvas


def draw(image,camera,start,end,sag,thickness,break_age=None):
    x0,y0=start
    dx,dy=end[0]-x0,end[1]-y0
    length=hypot(dx,dy)
    if length<1:return
    pieces=[(0.,1.)]
    if break_age is not None:
        gap=.02+.29*break_age
        pieces=[(0.,.48-gap),(.48+gap,1.)]
    alpha=255 if break_age is None else round(255*(1-break_age))
    for lo,hi in pieces:
        steps=max(2,round(22*(hi-lo)))
        vertices=(sdl2.SDL_Vertex*(2*steps+2))()
        indices=[]
        for i in range(steps+1):
            t=lo+(hi-lo)*i/steps
            y=y0+dy*t-sag*sin(pi*t)
            if break_age is not None:
                free=t/hi if lo==0 else (1-t)/(1-lo)
                y-=break_age*32*free**2
            sx,sy=camera.screen_point(x0+dx*t,y)
            for edge in (0,1):
                vertex=vertices[2*i+edge]
                vertex.position=sdl2.SDL_FPoint(sx,canvas.get_canvas_height()-1-sy+(edge-.40)*thickness*camera.zoom)
                vertex.color=sdl2.SDL_Color(255,255,255,alpha)
                vertex.tex_coord=sdl2.SDL_FPoint(t*min(1.,length/190),edge)
            if i<steps:
                k=2*i
                indices.extend((k,k+1,k+2,k+2,k+1,k+3))
        order=(c_int*len(indices))(*indices)
        sdl2.SDL_RenderGeometry(canvas.renderer,image.texture,vertices,len(vertices),order,len(order))
