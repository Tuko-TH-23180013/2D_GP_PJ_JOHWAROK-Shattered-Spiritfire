from equipment import ITEMS
import growth_settings as cfg


def draw(hud, game):
    from pico2d import pico2d as p2d
    from reward_icons import draw as draw_item,ATLAS,KEYS
    gear, player = game.gear, game.player
    for drop in gear.drops:
        if drop.consumed or drop is gear.pending:
            continue
        w,h = ATLAS['frames'][KEYS.index(drop.item_id)]['content'][2:] if drop.item_id in KEYS else (7,7)
        size=30*game.camera.zoom
        height=size*h/max(w,h)
        x,y=game.camera.screen_point(drop.x+drop.width/2,drop.y)
        # 바닥선에 실제 외형의 아래 끝을 맞추고 작은 받침광만 더한다.
        p2d.draw_rectangle(x-size*.30,y-1,x+size*.30,y+2,18,14,25,a=140,filled=True)
        p2d.draw_line(x-size*.16,y+2,x+size*.16,y+2,174,137,77)
        draw_item(game.visuals.reward_items,drop.item_id,x,y+height/2,size)
    target = gear.nearest(player)
    if target and not gear.open and gear.menu.progress <= 0:
        x, y = game.camera.screen_point(target.x+12, target.y+65)
        x = max(200, min(1080, x))
        hud.text(x, y, ITEMS[target.item_id].name, target.item_id, centered=True, font=hud.small)
        hud.text(x, y-20, f'F 장착/교체 · {cfg.HOLD_SECONDS:g}초 유지: 골드 {cfg.CONVERT_GOLD}',
                 f'F equip / hold {cfg.HOLD_SECONDS:g}s: {cfg.CONVERT_GOLD} gold',
                 centered=True, font=hud.small)
        if gear.hold_target is target:
            p2d.draw_rectangle(x-50, y-35, x-50+100*min(1, gear.hold_time/cfg.HOLD_SECONDS),
                               y-30, 240, 200, 100, filled=True)
