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


def body(sprites, p, camera, index, dx=0, dy=0, alpha=1, tint=(255,255,255), spirit=False, origin=None):
    w = h = CELL
    px,py = PIVOTS[index]
    ox,oy,facing,body_scale = origin or (p.x,p.y,p.facing,p.body_scale)
    if facing < 0:
        px = w-px
    scale = 82/270*body_scale
    image = sprites.skill_hero
    image.opacify(alpha)
    sdl2.SDL_SetTextureColorMod(image.texture,*tint)
    try:
        rect = (index%4*CELL,(2-index//4)*CELL,CELL,CELL)
        if spirit:
            sdl2.SDL_SetTextureBlendMode(image.texture,sdl2.SDL_BLENDMODE_ADD)
        image.clip_composite_draw(*rect,0,
            'h' if facing < 0 else '',
            *camera.screen_point(ox+p.width/2+(w/2-px)*scale+dx,
                                 oy+(py-h/2)*scale+dy),w*scale*camera.zoom,h*scale*camera.zoom)
    finally:
        image.opacify(1)
        sdl2.SDL_SetTextureBlendMode(image.texture,sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetTextureColorMod(image.texture,255,255,255)


def draw(sprites, p, camera):
    """원거리 발사체 없이 본체와 전방 근접 판정에만 겹친다."""
    draw_trail(sprites,p,camera)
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


def wisp(sprites,camera,x,y,size,opacity=1):
    image=sprites.hud.images['dash_ready']
    image.opacify(opacity)
    try:
        image.draw(*camera.screen_point(x,y),size*camera.zoom,size*1.4*camera.zoom)
    finally:
        image.opacify(1)
    # 두 점의 눈으로 단순한 불꽃과 모여드는 혼을 구분한다.
    for dx in (-size*.14,size*.14):
        p2d.draw_rectangle(*camera.screen_rect(x+dx-.7,y-.7,x+dx+.7,y+1),
                           20,45,95,a=int(255*opacity),filled=True)


def draw_trail(sprites,p,camera):
    if p.hp<=0:return
    for x,y,facing,scale,age,power in getattr(p.skills,'trail',()):
        fade=(1-age/.18)**2
        body(sprites,p,camera,6,alpha=.28*fade,tint=(120,230,255),
             origin=(x,y,facing,scale))
        if power>.15:
            wisp(sprites,camera,x+p.width/2,y+(28+age*80)*scale,
                 (8+7*power)*scale,.65*fade)


def draw_rush(sprites,p,camera):
    k=p.skills
    scale=p.body_scale
    if k.kind=='charge':
        cx=p.x+p.width/2-p.facing*16*scale
        cy=p.y+30*scale
        # 혼이 먼 곳에서 회전하며 몸/방망이로 수렴한다. 탭 구간에는 생략.
        if k.charge_ratio>0:
            q=k.charge_ratio
            for i in range(5):
                t=(k.age*1.8+i/5)%1
                radius=(6+78*(1-t)*(1-.4*q))*scale
                angle=i*2.4+k.age*4+t*2
                x=cx+math.cos(angle)*radius
                y=cy+20*scale+math.sin(angle)*radius*.65
                for j in range(1,4):
                    a=angle-j*.08
                    r=radius+j*3*scale
                    tx,ty=cx+math.cos(a)*r,cy+20*scale+math.sin(a)*r*.65
                    p2d.draw_rectangle(*camera.screen_rect(tx-1,ty-1,tx+1,ty+1),
                                       90,200,250,a=140-j*25,filled=True)
                wisp(sprites,camera,x,y,(13-7*t)*scale,.45+.5*q)
            flame(sprites,p,camera,4,cx+p.facing*10*scale,cy+5*scale,
                  (55+22*q)*scale,(42+35*q)*scale,.35+.3*q)
            p2d.draw_rectangle(*camera.screen_rect(p.x,p.y+90*scale,p.x+40*scale*k.charge_ratio,p.y+92*scale),100,235,255,filled=True)
        body(sprites,p,camera,pose(p),tint=(255,140,140) if p.hit_flash else (255,255,255))
        if k.charge_ratio>0:
            wisp(sprites,camera,cx,cy,(6+8*k.charge_ratio)*scale,.9)
            if k.charge_ratio>=1:
                wisp(sprites,camera,p.x+p.width/2+p.facing*3*scale,p.y+54*scale,11*scale,.8)
        return True
    if p.attack.phase in ('ACTIVE','RECOVERY'):
        import combat_skill_settings as cfg
        active=p.attack.phase=='ACTIVE'
        index=min(2,int(k.age/cfg.S_DURATION*3)) if active else 3
        if k.power>=.4:index+=4
        b=p.attack.bounds
        width=b.right-b.left+p.width*scale
        height=(b.top-b.bottom)*(.65+.35*k.power)
        cx=p.x+p.width/2+p.facing*(width/2-p.width*.75*scale)
        cy=p.y+max(35*scale,height/2)
        alpha=.85 if active else .5*max(0,1-(k.age-cfg.S_DURATION)/cfg.S_RECOVERY)
        flame(sprites,p,camera,index,cx,cy,width,height,alpha)
    body(sprites,p,camera,pose(p),tint=(255,140,140) if p.hit_flash else (255,255,255))
    return True


FX_CONTENT=((121,184,322,253),(98,158,342,280),(67,134,353,304),(79,137,367,310),
            (90,153,346,287),(32,92,384,345),(17,53,407,386),(26,48,391,370))


def flame(sprites,p,camera,index,x,y,w,h,alpha):
    image=sprites.rush_fx
    left,top,right,bottom=FX_CONTENT[index]
    sx=index%4*image.w//4+left-4
    sy=image.h-(index//4*image.h//2+bottom+4)
    image.opacify(alpha)
    try:
        image.clip_composite_draw(sx,sy,right-left+8,bottom-top+8,0,
            'h' if p.facing<0 else '',*camera.screen_point(x,y),w*camera.zoom,h*camera.zoom)
    finally:
        image.opacify(1)
