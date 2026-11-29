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
RUSH_BURST_TIME = .11  # 연출 전용 시험값. 이동/판정 수치와 분리.
RUSH_TRAIL_ALPHA = .42
# 몸에 두르는 혼의 고정 자리. 시간에 따라 각도/자리를 순환하지 않는다.
SOUL_ANCHORS = ((-35,48),(-24,69),(-3,78),(21,64),(31,34))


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
    from giant_skill_visual import draw as draw_giant
    if p.hp>0 and draw_giant(sprites,p,camera):return True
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
        body(sprites,p,camera,6,alpha=RUSH_TRAIL_ALPHA*fade,tint=(120,230,255),
             origin=(x,y,facing,scale))
        for i in range(3):
            px=x+p.width/2-facing*(i*5+age*35)*scale
            py=y+(18+i*17+math.sin(age*25+i)*6)*scale
            spark(camera,px,py,(1.2+power)*scale,fade*.75,(120,225,255))
        if power>.15:
            wisp(sprites,camera,x+p.width/2,y+(28+age*80)*scale,
                 (8+7*power)*scale,.65*fade)


def spark(camera,x,y,size,alpha,color):
    p2d.draw_rectangle(*camera.screen_rect(x-size,y-size,x+size,y+size),
                       *color,a=int(255*max(0,min(1,alpha))),filled=True)


def rush_burst(p,camera):
    """최초 출발 위치에서만 짧게 퍼지는 혼의 파문. 지면 유무와 무관."""
    k=p.skills
    if k.age>=RUSH_BURST_TIME or not k.trail:return
    x,y,facing,scale,_,power=k.trail[0]
    t=k.age/RUSH_BURST_TIME
    radius=(8+(25+20*power)*t)*scale
    for i in range(28):
        angle=i*math.tau/28
        px=x+p.width/2+math.cos(angle)*radius*.65
        py=y+37*scale+math.sin(angle)*radius
        spark(camera,px,py,(1+2*(1-t))*scale,(1-t)*(.5+.5*power),
              (180,240,255) if i%3 else (180,145,255))
    for i in range(7):
        px=x+p.width/2-facing*(12+45*t)*scale
        py=y+(10+i*9)*scale
        spark(camera,px,py,2*scale,(1-t)*.65,(100,215,255))


def draw_rush(sprites,p,camera):
    k=p.skills
    scale=p.body_scale
    if k.kind=='charge':
        cx=p.x+p.width/2-p.facing*16*scale
        cy=p.y+30*scale
        # 혼은 몸 주변의 고정 자리에 머물며 차징에 따라 가까이 모인다.
        if k.charge_ratio>0:
            q=k.charge_ratio
            soul_mantle(sprites,p,camera,q,k.age)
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
        rush_burst(p,camera)
        rear_flame(sprites,p,camera,index,alpha)
        # 몸 가까이에 겹치는 청록/보라 불꽃. 범위 밖으로 빛줄기를 늘리지 않는다.
        for i in range(2):
            flame(sprites,p,camera,index,
                  p.x+p.width/2+p.facing*(12+i*10)*scale,p.y+(35+i*8)*scale,
                  (85+35*k.power)*scale,(55+25*k.power)*scale,
                  alpha*(.40+.18*k.power),angle=(-.22 if i==0 else .18)*p.facing,
                  tint=(115,255,230) if i==0 else (195,145,255))
        flame(sprites,p,camera,index,cx,cy,width,height,alpha)
    body(sprites,p,camera,pose(p),tint=(255,140,140) if p.hit_flash else (255,255,255))
    if p.attack.phase=='ACTIVE':
        soul_mantle(sprites,p,camera,k.power,k.age,rushing=True)
        for target in p.attack.hit_targets:
            cx=target.x+target.width/2
            cy=target.y+target.height/2
            for i in range(8):
                a=i*math.tau/8+k.age*9
                r=(8+18*((k.age*7+i*.09)%1))*scale
                spark(camera,cx+math.cos(a)*r,cy+math.sin(a)*r,1.5*scale,.8,
                      (225,255,245) if i%2 else (100,225,255))
    return True


def rear_flame(sprites,p,camera,index,alpha):
    """후방 추진 꼬리. 이동한 만큼 길어지며 벽 앞에서는 길게 늘어나지 않는다."""
    k=p.skills
    if not k.trail:return
    scale=p.body_scale
    distance=abs(p.x-k.trail[0][0])
    width=min((105+40*k.power)*scale,distance+22*scale)
    height=(30+27*k.power)*scale
    cx=p.x+p.width/2-p.facing*(width*.5+8*scale)
    cy=p.y+35*scale
    # 끝이 본체에 닿고 가는 갈래가 뒤로 향하는 동일 방향의 불꽃.
    flame(sprites,p,camera,index,cx,cy,width,height,alpha*.8,
          tint=(115,235,255))
    flame(sprites,p,camera,index,cx-p.facing*5*scale,cy+13*scale,
          width*.85,height*.58,alpha*.5,tint=(180,140,255))
    for i in range(7):
        t=(i/7+k.age*3)%1
        x=p.x+p.width/2-p.facing*(12*scale+width*t)
        y=cy+math.sin(i*2.2)*height*.38
        spark(camera,x,y,(2.2-1.3*t)*scale,alpha*(1-t),(155,240,255))


def soul_mantle(sprites,p,camera,power,age,rushing=False):
    """고정된 혼의 띠. 작은 수직 부유만 허용하여 공전처럼 보이지 않게 한다."""
    scale=p.body_scale
    center=p.x+p.width/2
    for i,(dx,dy) in enumerate(SOUL_ANCHORS):
        if rushing and power<.15 and i%2:
            continue
        spread=1.12-.12*power
        x=center+p.facing*dx*spread*scale
        y=p.y+(dy+math.sin(age*5+i*1.7)*1.5)*scale
        size=(8+5*power)*(1+.05*math.sin(age*9+i))*scale
        wisp(sprites,camera,x,y,size,.5+.35*power)
        # 돌진 때 꼬리만 뒤로 흐르고 혼의 중심은 몸의 같은 자리를 유지한다.
        if rushing:
            for j in range(1,4):
                spark(camera,x-p.facing*j*4*scale,y+(j%2)*scale,
                      max(.6,1.7-j*.3)*scale,(.45-j*.09)*(.5+.5*power),(115,225,255))


FX_CONTENT=((121,184,322,253),(98,158,342,280),(67,134,353,304),(79,137,367,310),
            (90,153,346,287),(32,92,384,345),(17,53,407,386),(26,48,391,370))


def flame(sprites,p,camera,index,x,y,w,h,alpha,angle=0,tint=(255,255,255)):
    image=sprites.rush_fx
    left,top,right,bottom=FX_CONTENT[index]
    sx=index%4*image.w//4+left-4
    sy=image.h-(index//4*image.h//2+bottom+4)
    image.opacify(alpha)
    sdl2.SDL_SetTextureColorMod(image.texture,*tint)
    try:
        image.clip_composite_draw(sx,sy,right-left+8,bottom-top+8,angle,
            'h' if p.facing<0 else '',*camera.screen_point(x,y),w*camera.zoom,h*camera.zoom)
    finally:
        image.opacify(1)
        sdl2.SDL_SetTextureColorMod(image.texture,255,255,255)
