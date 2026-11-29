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


def draw(hud,game):
    from pico2d import pico2d as p2d
    from .play import frame,CYAN,GOLD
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
    x,y=project(game.player.x+game.player.width/2,game.player.y+game.player.height/2,stage)
    p2d.draw_rectangle(x-4,y-4,x+4,y+4,8,15,24,filled=True)
    p2d.draw_rectangle(x-2,y-2,x+2,y+2,*CYAN,filled=True)
    p2d.draw_line(x,y+7,x-3,y+10,*CYAN)
    p2d.draw_line(x,y+7,x+3,y+10,*CYAN)
    hud.text(LEFT, BOTTOM-18,'■ 벽  ━ 발판  ◆ 나', 'Solid / Platform / You',font=hud.small,color=GOLD)
