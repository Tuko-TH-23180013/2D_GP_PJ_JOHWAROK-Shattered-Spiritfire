"""Minimap geometry is sourced from actual collision solids, not decorative art."""
LEFT,BOTTOM,WIDTH,HEIGHT=30,550,240,120


def project(x,y,stage):
    return (LEFT+WIDTH*max(0,min(stage.width,x))/stage.width,
            BOTTOM+HEIGHT*max(0,min(stage.height,y))/stage.height)


def terrain(world,stage):
    result=[]
    for solid in world.solids:
        l,b=max(0,solid.left),max(0,solid.bottom)
        r,t=min(stage.width,solid.right),min(stage.height,solid.top)
        if r<=l or t<=b:
            continue
        x,y=project(l,b,stage)
        right,top=project(r,t,stage)
        if solid.one_way:
            result.append(('platform',(x,max(BOTTOM,top-2),right,top)))
        else:
            result.append(('solid',(x,y,right,top)))
    return result


def chest_markers(game):
    return [(chest.kind,project(chest.x+6,chest.y+35,game.stage))
            for chest in game.gear.chests if not chest.opened and not chest.claimed]


SHOP_ICONS = {
    'forge': ('0010100','0101100','0111110','1111111','1000001','1111111','1100011'),
    'meal':     ('0010100','0101000','0000000','1111111','0111110','0011100','0011100'),
    'items':    ('1111111','1000001','1010101','1111111','1000001','1101101','1111111'),
    'draw':     ('0011100','0110110','1101011','1011101','1101011','0110110','0011100'),
}


def draw_actor(x,y,color):
    from pico2d import pico2d as p
    p.draw_rectangle(x-4,y-4,x+4,y+4,8,15,24,filled=True)
    p.draw_rectangle(x-2,y-2,x+2,y+2,*color,filled=True)


def draw_npc(position,floor,stage,player_point):
    from .play import VIOLET
    x,y=project(position,floor,stage)
    px,py=player_point
    if abs(y-py)<8 and abs(x-px)<9:
        x=px+9 if x>=px else px-9
    draw_actor(x,y+4,VIOLET)


def draw_shop_icons(stage,player_point):
    from pico2d import pico2d as p
    from shop import STALLS, VOICES, stall_floor
    from .play import GOLD
    for key,(position,_) in STALLS.items():
        x,y=project(position,stall_floor(key),stage)
        if key in VOICES:
            draw_npc(position,stall_floor(key),stage,player_point)
            continue
        top=y+24
        p.draw_rectangle(x-9,top-16,x+9,top+2,12,17,29,filled=True)
        for row,line in enumerate(SHOP_ICONS[key]):
            for col,pixel in enumerate(line):
                if pixel=='1':
                    l,b=round(x-7+2*col),round(top-2*row-2)
                    p.draw_rectangle(l,b,l+1,b+1,*GOLD,filled=True)


def draw(hud,game):
    from pico2d import pico2d as p2d
    from .play import frame,CYAN
    stage=game.stage
    frame((LEFT-5,BOTTOM-5,LEFT+WIDTH+5,BOTTOM+HEIGHT+5))
    for kind,rect in terrain(game.world,stage):
        if kind=='solid':
            p2d.draw_rectangle(*rect,68,80,99,filled=True)
            p2d.draw_rectangle(*rect,135,148,163)
        else:
            p2d.draw_rectangle(*rect,128,210,186,filled=True)
    for enemy in game.enemies+([game.boss] if game.boss and game.boss.hp>0 else []):
        if enemy.hp>0:
            x,y=project(enemy.x+enemy.width/2,enemy.y+enemy.height/2,stage)
            p2d.draw_rectangle(x-2,y-2,x+2,y+2,250,92,96,filled=True)
    gate=stage.boss_entrance
    x,y=project((gate.left+gate.right)/2,gate.bottom+30,stage)
    color=CYAN if game.portal_open else (186,137,220)
    p2d.draw_rectangle(x-4,y-4,x+4,y+5,*color)
    if not game.portal_open:
        p2d.draw_line(x-3,y-3,x+3,y+4,*color)
    for kind,(x,y) in chest_markers(game):
        color=(245,194,91) if kind=='item' else (196,143,248)
        p2d.draw_rectangle(x-5,y-4,x+5,y+4,8,15,24,filled=True)
        p2d.draw_rectangle(x-4,y-3,x+4,y+3,*color)
        p2d.draw_line(x-4,y+1,x+4,y+1,*color)
        p2d.draw_rectangle(x,y-1,x+1,y+1,*color,filled=True)
    x,y=project(game.player.x+game.player.width/2,game.player.y,stage)
    if stage.category in ('save','shop'):
        draw_shop_icons(stage,(x,y))
    elif stage.category=='home':
        from archive_menu import DESK_X
        ax,ay=project(DESK_X,100,stage)
        p2d.draw_rectangle(ax-4,ay+4,ax+4,ay+11,206,181,117,filled=True)
        from gamtu import RESIDENTS
        for npc in RESIDENTS:
            draw_npc(npc.x,stage.start_position[1],stage,(x,y))
    draw_actor(x,y+4,CYAN)
