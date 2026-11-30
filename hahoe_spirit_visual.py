"""축적은 몸 바깥 혼불, 검무는 실제 판정 전체 예고와 가느다란 검흔."""



def draw(actor,camera,eruption_image):
    from pico2d import pico2d as p
    import sdl2
    sdl2.SDL_SetRenderDrawBlendMode(p.renderer,sdl2.SDL_BLENDMODE_BLEND)
    spirit=actor.spirit
    if spirit.mode=='CHARGE':
        from hahoe_charge_visual import draw as draw_charge
        draw_charge(actor,camera)
        return
    if spirit.eruption_left > 0:
        from hahoe_settings import SPIRIT_ERUPTION_SECONDS
        progress=1-spirit.eruption_left/SPIRIT_ERUPTION_SECONDS
        frame = min(5, int(progress * 6))
        cell = eruption_image.w // 3
        width = (140 + 185 * (1 - (1 - progress) ** 2)) * camera.zoom
        center = camera.screen_point(actor.x + actor.width / 2, actor.y + actor.height * .72)
        eruption_image.clip_draw(frame % 3 * cell, (1 - frame // 3) * cell,
                                 cell, cell, *center, width, width * .70)
    a=actor.attack
    for cut in getattr(a,'cuts',(a,)):
        draw_cut(cut,camera)
    draw_hits(a,camera)


def draw_cut(a,camera):
    from pico2d import pico2d as p
    import sdl2
    b=a.warning
    if a.phase=='STARTUP':
        progress=a.elapsed/a.data.startup
        # 실제 사선 판정과 같은 평행사변형. 바깥 사각형까지 위험하다고 표시하지 않는다.
        import ctypes
        vertices=(sdl2.SDL_Vertex*4)()
        for i,(x,y) in enumerate(a.polygon):
            sx,sy=camera.screen_point(x,y)
            vertices[i].position=sdl2.SDL_FPoint(sx,p.get_canvas_height()-1-sy)
            vertices[i].color=sdl2.SDL_Color(210,30,50,int(40+40*progress))
        indices=(ctypes.c_int*6)(0,1,2,0,2,3)
        sdl2.SDL_RenderGeometry(p.renderer,None,vertices,4,indices,6)
        for i,(x,y) in enumerate(a.polygon):
            ex,ey=a.polygon[(i+1)%4]
            for j in range(35):
                t=j/34;sx,sy=camera.screen_point(x+(ex-x)*t,y+(ey-y)*t)
                p.draw_rectangle(sx-1,sy-1,sx+1,sy+1,255,90,105,filled=True)
        return
    from hahoe_fx import rift
    rift(a,camera)

def draw_hits(a,camera):
    from hahoe_fx import hits
    hits(a.hit_effects,camera,58)
