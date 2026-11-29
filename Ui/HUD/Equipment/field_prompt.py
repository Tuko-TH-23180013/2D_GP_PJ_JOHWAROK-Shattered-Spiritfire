from equipment import ITEMS
import growth_settings as cfg


def draw(hud, game):
    from pico2d import pico2d as p2d
    gear, player = game.gear, game.player
    for drop in gear.drops:
        if drop.consumed:
            continue
        p2d.draw_rectangle(*game.camera.screen_rect(drop.x, drop.y, drop.x+24, drop.y+24),
                           235, 190, 105, filled=True)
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
