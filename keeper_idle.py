"""비전록을 짚은 손과 책을 고정한 채 붓을 든 손목만 움직인다."""
from bisect import bisect_right
from ctypes import c_int
from functools import lru_cache

import sdl2
from pico2d import pico2d as canvas

# 시간, 붓대 기울기, 손목의 아래쪽 이동량. 원본 그림의 픽셀 단위다.
STROKES = ((0,0,0), (.65,0,0), (.86,-18,-6), (1.15,19,9),
           (1.28,17,8), (1.46,-10,-4), (1.72,16,7),
           (1.98,-6,-3), (2.22,0,0), (3.1,0,0))
TIMES = tuple(pose[0] for pose in STROKES)


@lru_cache(maxsize=1)
def brush_mesh(src,texture_w,texture_h):
    left,bottom,w,h = src
    # 원본 셀 좌상단 기준. 왼쪽 소매와 붓 주위에만 관절점을 둔다.
    xs = (0,28,46,64,84,99,112,w)
    ys = (0,135,156,180,206,229,244,260,272,h)
    points = []
    for y in ys:
        for x in xs:
            mask = max(0,min(1,(x-22)/18,(112-x)/23,(y-135)/17,(272-y)/24))
            points.append((x,y,mask,(left+x)/texture_w,(texture_h-bottom-h+y)/texture_h))
    indices = []
    for row in range(len(ys)-1):
        for col in range(len(xs)-1):
            i = row*len(xs)+col
            j = i+len(xs)
            indices.extend((i,i+1,j,i+1,j+1,j))
    return points,(c_int*len(indices))(*indices)


def draw(image,src,cx,base,width,height,elapsed):
    t = elapsed % TIMES[-1]
    i = bisect_right(TIMES,t)-1
    start,tilt,drop = STROKES[i]
    end,next_tilt,next_drop = STROKES[i+1]
    u = (t-start)/(end-start)
    u = u*u*(3-2*u)
    tilt += (next_tilt-tilt)*u
    drop += (next_drop-drop)*u
    points,indices = brush_mesh(src,image.w,image.h)
    vertices = (sdl2.SDL_Vertex*len(points))()
    top = canvas.get_canvas_height()-1-base-height
    for vertex,(x,y,mask,tx,ty) in zip(vertices,points):
        lever = (235-y)/77
        vertex.position = sdl2.SDL_FPoint(cx-width/2+(x+mask*tilt*lever)*width/src[2],
                                          top+(y+mask*drop)*height/src[3])
        vertex.tex_coord = sdl2.SDL_FPoint(tx,ty)
        vertex.color = sdl2.SDL_Color(255,255,255,255)
    sdl2.SDL_RenderGeometry(canvas.renderer,image.texture,vertices,len(points),indices,len(indices))
