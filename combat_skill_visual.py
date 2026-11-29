"""기존 데모 시트의 포즈와 판정에 붙이는 청염 잔영. 판정 생성 없음."""
import math
from pico2d import pico2d as p2d
import sdl2
from basic_combo_visual import ATLAS, source_rect


def pose(p):
    a = p.attack
    return (p.skills.hit_index % 2)*3 + (0 if a.phase == 'STARTUP' else 1 if a.phase == 'ACTIVE' else 2)


def body(sprites, p, camera, index, dx=0, dy=0, alpha=1, tint=(255,255,255), spirit=False):
    f = ATLAS['hero_basic_combo']['frames'][index]
    x,y,w,h = f['cell']
    px,py = f['foot'][0]-x, f['foot'][1]-y
    if p.facing < 0:
        px = w-px
    scale = 82/260*p.body_scale
    image = sprites.basic_combo
    image.opacify(alpha)
    sdl2.SDL_SetTextureColorMod(image.texture,*tint)
    try:
        rect = source_rect('hero_basic_combo',index)
        if spirit:
            # 하체를 덜어낸 상체 잔영. 잘린 아래쪽은 청염 픽셀로 흩어진다.
            cut = int(h*.30)
            rect = (rect[0],rect[1]+cut,rect[2],rect[3]-cut)
            h -= cut
            sdl2.SDL_SetTextureBlendMode(image.texture,sdl2.SDL_BLENDMODE_ADD)
        image.clip_composite_draw(*rect,0,
            'h' if p.facing < 0 else '',
            *camera.screen_point(p.x+p.width/2+(w/2-px)*scale+dx,
                                 p.y+(py-h/2)*scale+dy),w*scale*camera.zoom,h*scale*camera.zoom)
    finally:
        image.opacify(1)
        sdl2.SDL_SetTextureBlendMode(image.texture,sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetTextureColorMod(image.texture,255,255,255)


def draw(sprites, p, camera):
    """원거리 발사체 없이 본체와 전방 근접 판정에만 겹친다."""
    if not p.skills.busy or p.hp <= 0:
        return False
    k = p.skills
    index = pose(p)
    for i in (2,1):
        merge = .35 if k.hit_index==4 else 1
        dx,dy = p.facing*(18+12*i)*merge,(12+18*i)*merge
        body(sprites,p,camera,(index+3*i)%6,dx,dy,
             .48,(80,235,255) if i==1 else (175,150,255),spirit=True)
        for n in range(9):
            t=(n*.137+k.age*2)%1
            x=p.x+p.width/2+dx+math.sin(n*2.4)*12*p.body_scale
            y=p.y+dy+(12+t*35)*p.body_scale
            size=(1-t)*3+1
            p2d.draw_rectangle(*camera.screen_rect(x-size,y-size,x+size,y+size),
                               100,220,255,a=int(180*(1-t)),filled=True)
    body(sprites,p,camera,index,tint=(255,140,140) if p.hit_flash else (255,255,255))
    a = p.attack
    if a.phase == 'ACTIVE':
        b = a.bounds
        image = sprites.basic_fx
        image.opacify(.85)
        try:
            for i in range(2):
                sdl2.SDL_SetTextureColorMod(image.texture,*((110,255,230) if i==0 else (190,140,255)))
                image.clip_composite_draw(*source_rect('basic_combo_fx',(k.hit_index%3)*3+1,True),
                    (-.20 if i==0 else .20)*p.facing,'h' if p.facing < 0 else '',
                    *camera.screen_point((b.left+b.right)/2,(b.bottom+b.top)/2),
                    (b.right-b.left)*camera.zoom,(b.top-b.bottom)*camera.zoom*(1-.25*i))
        finally:
            image.opacify(1)
            sdl2.SDL_SetTextureColorMod(image.texture,255,255,255)
        # 날카로운 네모 불씨: 같은 판정 안에서만 맥동.
        for i in range(12):
            t = (i*.173+k.age*3)%1
            x = b.left+(b.right-b.left)*t
            y = b.bottom+(b.top-b.bottom)*(.5+.42*math.sin(i*2.4+k.age*22))
            p2d.draw_rectangle(*camera.screen_rect(x-1,y-1,x+2,y+2),160,245,255,filled=True)
    return True
