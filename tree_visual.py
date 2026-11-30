"""Front-facing sacred guardian, living branch ledges and attack footprints."""
from math import sin,pi,cos
from pathlib import Path
from pico2d import pico2d as p
from sdl2 import SDL_SetTextureColorMod
SHEET=Path(__file__).resolve().parent/'Sprite_sheet/Monster/main/sacred_tree_twilight.png'


from tree_rope import draw as draw_rope


def plate(image, index, camera, x, y, width, height, opacity=1., angle=0., flip=''):
    if width<1 or height<1 or opacity<=0:
        return
    col,row=index%4,index//4
    l,r=round(col*image.w/4),round((col+1)*image.w/4)
    top,bottom=round(row*image.h/2),round((row+1)*image.h/2)
    image.opacify(min(1.,opacity))
    try:
        image.clip_composite_draw(l,image.h-bottom,r-l,bottom-top,angle,flip,
                                  *camera.screen_point(x,y),width*camera.zoom,height*camera.zoom)
    finally:
        image.opacify(1.)


def draw_sled(image,rope,a,camera):
    wind=min(1.,a.elapsed/a.data.startup)
    rest=max(0.,(a.elapsed-a.data.startup-a.data.active)/a.data.recovery)
    broken=a.phase=='RECOVERY'
    frame=3 if broken else 2 if a.phase=='ACTIVE' else int(wind>.55)
    cw,ch=image.w//2,image.h//2
    direction=-a.facing
    x,y=a.sled_x,a.floor
    height=a.sled_height*min(1.,.15+wind*1.7)
    width=a.sled_radius*2.55
    eye=x+direction*width*.18
    anchor=a.center+a.facing*(a.sled_inner-a.sled_radius)
    sag=12*(1-wind)
    draw_rope(rope,camera,(eye,y+height*.55),(anchor,y+height*.55+18),
              sag,10, min(1.,rest/.75) if broken else None)
    image.opacify(max(0.,1-rest) if broken else 1.)
    try:
        image.clip_composite_draw(frame%2*cw,(1-frame//2)*ch,cw,ch,0,
                                  'h' if direction<0 else '',*camera.screen_point(x,y+height*.54),
                                  width*camera.zoom,height*1.3*camera.zoom)
    finally:
        image.opacify(1)


def draw_area(attack,camera):
    active=attack.phase=='ACTIVE'
    zones=attack.zones if active else attack.warning_zones
    wind=min(1.,attack.elapsed/attack.data.startup)
    for zone in zones:
        l,r,y,top=zone.left,zone.right,zone.bottom,zone.top
        p.draw_rectangle(*camera.screen_rect(l,y,r,top),166,43,65,a=57 if active else 28,filled=True)
        p.draw_rectangle(*camera.screen_rect(l,y,r,y+3),223,99,94,filled=True)
        if attack.move=='ROOTS':
            # Forked silhouettes stay inside each damaging patch.
            for x in range(int(l)+8,int(r)-8,36):
                tip=y+(top-y)*(.68+.28*abs(sin(x))) if active else y+7+5*wind
                bend=min(r-2,x+7)
                p.draw_line(*camera.screen_point(x,y),*camera.screen_point(bend,tip),157,99,111)
                p.draw_line(*camera.screen_point(x+2,y+(tip-y)*.48),*camera.screen_point(x-6,y+(tip-y)*.73),121,88,103)
        elif attack.move=='QUAKE':
            if active:
                mid=(l+r)/2
                p.draw_line(*camera.screen_point(l,y+3),*camera.screen_point(mid,top),230,175,133)
                p.draw_line(*camera.screen_point(mid,top),*camera.screen_point(r,y+3),193,131,117)
            else:
                # Three descending heel marks indicate the current footfall.
                for j in range(attack.beat+1):
                    x=attack.center+(j-attack.beat/2)*15
                    p.draw_rectangle(*camera.screen_rect(x-4,y+8,x+4,y+11+18*(1-wind)),221,166,127,filled=True)
        else:
            for x in range(int(l)+10,int(r)-10,38):
                depth=32 if active else 8+8*wind
                p.draw_line(*camera.screen_point(x-8,top),*camera.screen_point(x,top-depth),159,153,193)
                p.draw_line(*camera.screen_point(x,top-depth),*camera.screen_point(x+5,top),121,137,181)
    if attack.move in ('ROOTS','SHADOW'):
        half=102 if attack.move=='ROOTS' else attack.shelter_half
        for edge in (attack.safe-half,attack.safe+half):
            p.draw_line(*camera.screen_point(edge,attack.floor),*camera.screen_point(edge,attack.floor+12),149,203,183)


def draw_bite(attack, camera):
    zone, = attack.zones
    elapsed = attack.elapsed - attack.data.startup
    rest = elapsed - attack.data.active
    # The two tooth rows meet exactly when the damaging interval ends.
    gap = 1 - max(0, min(1, elapsed / attack.data.active))
    fade = 1 - max(0, rest) / .22
    if fade <= 0:
        return
    middle = (zone.bottom + zone.top) / 2
    height = (zone.top - zone.bottom) / 2
    if elapsed < 0:
        pulse = .5 + .5 * sin(attack.elapsed * 15)
        for x in (zone.left, zone.right):
            p.draw_rectangle(*camera.screen_rect(x-2, zone.bottom, x+2, zone.top),
                             255, 105, 96, a=int(150+85*pulse), filled=True)
    for side in (-1, 1):
        edge = middle + side * height * gap
        for index in range(9):
            x = zone.left + (index + .5) * (zone.right-zone.left) / 9
            depth = min(18 * fade, height * gap)
            for step, width in enumerate((8, 6, 4, 2)):
                y1 = edge - side * depth * step / 4
                y2 = edge - side * depth * (step+1) / 4
                p.draw_rectangle(*camera.screen_rect(x-width, min(y1,y2), x+width, max(y1,y2)),
                                 255, 107, 91, a=int(245*fade), filled=True)
                p.draw_rectangle(*camera.screen_rect(x-1, min(y1,y2), x+1, max(y1,y2)),
                                 255, 226, 179, a=int(245*fade), filled=True)


def draw_fusion(fx,camera, center, chest, age):
    from sacred_tree import FUSION_IMPACT
    # Successive wisps bend in from alternating sides, converging on the mask.
    for i in range(6):
        t=(age-i*.105)/1.02
        if not 0<t<1:
            continue
        side=1 if i%2 else -1
        x=center+side*(1-t)*(172+i*17)
        y=chest+(1-t)*(i*25-70)+sin(t*pi)*(52-i*4)
        size=36*min(1,t*9,(1-t)*12)
        plate(fx,0,camera,x,y,size,size*1.18,angle=.28*side)
    pulse=max(0,1-abs(age-FUSION_IMPACT)/.48)
    if pulse:
        plate(fx,7,camera,center,chest,176,153,pulse*.85)
        for i in range(11):
            angle=i*2.4
            x,y=center,chest
            for segment in range(3):
                length=(18+5*segment)*pulse
                bend=angle+sin(i+segment)*.4
                end=(x+cos(bend)*length,y+sin(bend)*length)
                p.draw_line(*camera.screen_point(x,y),*camera.screen_point(*end),193,153,216)
                x,y=end


def draw(image,arm,sled,rope,b,camera,collapse,fx):
    if b.hp<=0:
        center=b.x+b.width/2
        # Hold the split face long enough to see the horned spirit leave the wood.
        frame=sum(b.death_age>=cut for cut in (.18,.38,.62,.90,1.18,1.5,1.86))
        plate(collapse,frame,camera,center,b.y+192,684,416)
        burst=max(0,1-abs(b.death_age-1.15)/.3)
        plate(fx,7,camera,center,b.y+97,245,170,burst*.64)
        draw_departure(b,camera,center,fx)
        return
    a=b.attack
    phase=b.phase_number
    pose=0
    if b.scene=='entrance':
        from sacred_tree import REVEAL_TIME
        age=b.scene_time
        center=b.x+b.width/2
        if .8 < age < REVEAL_TIME:
            gather=(age-.8)/(REVEAL_TIME-.8)
            for i in range(13):
                angle=i*2.4+gather*.6
                x=center+sin(angle)*(1-gather)*205
                y=b.y+155+sin(angle+1.57)*(1-gather)*100
                size=(12+i%4*3)*min(1,gather*4)
                plate(fx,0,camera,x,y,size,size*1.2,.85)
            plate(fx,1,camera,center,b.y+155,95*gather,78*gather,gather*.75,angle=gather*.8)
        if age < REVEAL_TIME:
            return
        pose=1 if age<REVEAL_TIME+1.35 else 0
    elif b.scene=='fusion':
        from sacred_tree import FUSION_IMPACT
        phase=1 if b.scene_time<FUSION_IMPACT else 2
        pose=1 if phase==1 else (2 if b.scene_time<2.75 else 0)
    elif a:
        pose=0 if a.move=='STEP' else (1 if a.phase=='STARTUP' else 2)
        if a.move=='BITE' and a.phase=='RECOVERY':
            pose=0
    elif b.binding or b.state=='DOWN':
        pose=1 if b.binding else 2
    c=b.x+b.width/2
    height=416+2*sin(b.age*2)
    if b.state=='DOWN':
        height*=.73
    twist=0.
    if b.scene=='fusion':
        tension=max(0,1-abs(b.scene_time-FUSION_IMPACT)/.87)
        twist=.09*sin(b.scene_time*7)*tension
        height*=1-.10*tension
    sx,sy=camera.screen_point(c,b.y+height*.47)
    light=min(1,.18+max(0,b.scene_time-REVEAL_TIME)*1.8) if b.scene=='entrance' else 1
    SDL_SetTextureColorMod(image.texture,int(255*light),160 if b.hit_flash>0 else int(255*light),150 if b.hit_flash>0 else int(255*light))
    flip='h' if a and a.move!='STEP' and a.facing>0 and phase==1 else ''
    image.clip_composite_draw(pose*512,(2-phase)*512,512,512,twist,flip,sx,sy,
                              684*camera.zoom,height*camera.zoom)
    if b.scene=='fusion':
        draw_fusion(fx,camera,c,b.y+height*.54,b.scene_time)
    if b.scene=='entrance' and b.limbs:
        wrist=b.limbs[0]
        lift=wrist.top-b.y-83
        grip=(wrist.left+wrist.right)/2
        release=max(0,min(1,(b.scene_time-3.88)/.82))
        draw_rope(rope,camera,(32,b.y+140),(grip,wrist.top),
                  max(4,45-lift*.66),8,release if release else None)
    SDL_SetTextureColorMod(arm.texture,int(159*light),int(155*light),int(179*light))
    for i,ledge in enumerate(b.limbs):
        width=(ledge.right-ledge.left)*1.34
        arm_height=width*.34
        center=(ledge.left+ledge.right)/2
        arm.composite_draw(0,'h' if i>=2 else '',*camera.screen_point(center,ledge.top-arm_height*.12),
                           width*camera.zoom,arm_height*camera.zoom)
    if b.limbs and (b.binding or b.binding_broken or (a and a.move=='GRASP')):
        from sacred_tree import BIND_SECONDS
        tension=1-b.binding/BIND_SECONDS
        broken=b.binding_broken>0
        for side in (-1,1):
            wrist=b.limbs[0 if side<0 else 2]
            grip=(wrist.left+wrist.right)/2-side*25
            draw_rope(rope,camera,(c+side*78,b.y+height*.27),
                      (grip,wrist.top-3),34*(1-tension),15,
                      1-b.binding_broken/.6 if broken else None)
    if a and a.move=='STEP' and a.phase=='ACTIVE':
        zone,=a.zones
        p.draw_rectangle(*camera.screen_rect(zone.left,zone.bottom,zone.right,zone.top),
                         235,69,71,a=75,filled=True)
        p.draw_line(*camera.screen_point(zone.left,zone.bottom+1),
                    *camera.screen_point(zone.right,zone.bottom+1),255,129,95)
    elif a and a.move in ('ROOTS','QUAKE','SHADOW') and a.phase in ('STARTUP','ACTIVE'):
        draw_area(a,camera)
    elif a and a.phase in ('STARTUP','ACTIVE'):
        active=a.phase=='ACTIVE'
        for z in (a.zones if active else a.warning_zones):
            p.draw_rectangle(*camera.screen_rect(z.left,z.bottom,z.right,z.top),197,45,61,
                             a=75 if active else 36,filled=True)
            p.draw_rectangle(*camera.screen_rect(z.left,z.bottom,z.right,z.bottom+4),244,96,78,filled=True)
    if a and a.move=='STEP':
        draw_sled(sled,rope,a,camera)
    elif a and a.move=='BITE':
        draw_bite(a,camera)


def draw_departure(b,camera,center,fx):
    from sacred_tree import DEPARTURE_SECONDS
    age=b.death_age
    if age<.78:
        return
    def ease(t):
        t=max(0,min(1,t))
        return t*t*(3-2*t)
    target_x,target_y=getattr(b,'spirit_target',(center-95,b.y+80))
    meet=ease((age-.78)/1.00)
    leave=ease((age-2.65)/1.25)
    x=center+(target_x-center)*meet
    y=b.y+282+(target_y-b.y-282)*meet+48*sin(pi*meet)
    x+=(b.arena-50-x)*leave
    y+=8*sin(age*6)+78*leave
    scale=ease((age-.78)/.18)*ease((DEPARTURE_SECONDS-age)/.55)
    plate(fx,0,camera,x,y,48*scale,59*scale,angle=.09*sin(age*6))
