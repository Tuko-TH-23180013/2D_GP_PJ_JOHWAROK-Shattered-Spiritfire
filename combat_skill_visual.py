"""스킬 전용 데모 시트와 청염 연출. 물리·피해 판정을 생성하지 않는다."""
import math
from pathlib import Path
from pico2d import pico2d as p2d
import sdl2
from basic_combo_visual import source_rect

ROOT = Path(__file__).resolve().parent/'Sprite_sheet'/'Hero_skill_demo_v2'
CELL = 362
PIVOTS = ((191,322),(186,322),(190,322),(193,322),
          (195,291),(193,291),(170,291),(184,297),
          (181,339),(181,337),(181,335),(181,339))


def pose(p):
    k = p.skills
    if k.kind == 'charge':
        return 4 if k.charge_ratio < .5 else 5
    if k.kind == 'rush':
        return 6 if k.age < .07 else 7
    if k.hit_index == 4:
        return 2 if p.attack.phase == 'STARTUP' else 3
    return 0 if k.age < .10 else 1


def body(sprites, p, camera, index, dx=0, dy=0, alpha=1, tint=(255,255,255), spirit=False):
    w = h = CELL
    px,py = PIVOTS[index]
    if p.facing < 0:
        px = w-px
    scale = 82/270*p.body_scale
    image = sprites.skill_hero
    image.opacify(alpha)
    sdl2.SDL_SetTextureColorMod(image.texture,*tint)
    try:
        rect = (index%4*CELL,(2-index//4)*CELL,CELL,CELL)
        if spirit:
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
    if k.kind != 'flurry':
        return draw_rush(sprites,p,camera)
    index = pose(p)
    for i in (2,1):
        merge = .35 if k.hit_index==4 else 1
        dx,dy = p.facing*(18+12*i)*merge*p.body_scale,(6+12*i)*merge*p.body_scale
        ghost_index = 11 if k.hit_index==4 else 8+(k.hit_index+i)%3
        body(sprites,p,camera,ghost_index,dx,dy,
             .62,(170,255,255) if i==1 else (215,180,255),spirit=True)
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


def draw_rush(sprites,p,camera):
    k=p.skills
    scale=p.body_scale
    if k.kind=='charge':
        body(sprites,p,camera,pose(p),tint=(255,140,140) if p.hit_flash else (255,255,255))
        # 탭 구간은 예비 모션/불씨를 강조하지 않는다. 이후 수렴하며 완충을 알린다.
        if k.charge_ratio>0:
            cx=p.x+p.width/2-p.facing*16*scale
            cy=p.y+35*scale
            for i in range(20):
                t=(k.age*2+i/20)%1
                radius=(34*(1-t)+3)*scale
                angle=i*2.4+k.age*5
                x=cx+math.cos(angle)*radius
                y=cy+math.sin(angle)*radius
                size=(1+k.charge_ratio*2)*scale
                p2d.draw_rectangle(*camera.screen_rect(x-size,y-size,x+size,y+size),
                                   120,225,255,a=int(80+160*t),filled=True)
            if k.charge_ratio>=1:
                for dx,dy in ((12,2),(2,12)):
                    p2d.draw_rectangle(*camera.screen_rect(cx-dx,cy-dy,cx+dx,cy+dy),240,255,225,filled=True)
            p2d.draw_rectangle(*camera.screen_rect(p.x,p.y+90*scale,p.x+40*scale*k.charge_ratio,p.y+92*scale),100,235,255,filled=True)
        return True
    if k.rushing:
        body(sprites,p,camera,6,-p.facing*18*scale,0,.30,(120,210,255))
    body(sprites,p,camera,pose(p),tint=(255,140,140) if p.hit_flash else (255,255,255))
    if p.attack.phase=='ACTIVE':
        b=p.attack.bounds
        # 폭쇄 전용 수평 청염: 뒤쪽 실선/앞쪽 불꽃 갈래. 평타 원호와 구분한다.
        for layer,color in enumerate(((70,75,190),(50,160,235),(135,245,255),(245,255,235))):
            for i in range(28):
                t=i/27
                x=(b.left+(b.right-b.left)*t if p.facing>0 else b.right-(b.right-b.left)*t)
                half=(b.top-b.bottom)*(.46-layer*.095)*(1-.65*t)
                y=(b.bottom+b.top)/2+math.sin(t*10+k.age*40)*3*scale
                width=(b.right-b.left)/28
                p2d.draw_rectangle(*camera.screen_rect(x-width/2,y-half,x+width/2,y+half),
                                   *color,a=155+layer*25,filled=True)
        for i in range(15):
            t=(i*.193+k.age*3)%1
            x=b.left+t*(b.right-b.left)
            y=b.bottom+(b.top-b.bottom)*(.5+.46*math.sin(i*3+k.age*20))
            p2d.draw_rectangle(*camera.screen_rect(x-2,y-2,x+2,y+2),165,245,255,filled=True)
    return True
