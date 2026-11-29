"""장승마을에 들어가기 전 거점과 출정 통로."""
from pathlib import Path

import sdl2
from pico2d import pico2d as p2d

from life_visual import draw as draw_life
from map_route import Room
from settings import PHYSICS_STEP, WINDOW_HEIGHT


HOME = -2
PASSAGE = -1
ROOMS = {
    HOME: Room('감투 안쪽', 'home', 1440, start_position=(155, 100),
               exit_position=(705, 100)),
    PASSAGE: Room('장승마을 출정길', 'passage', 860, exit_position=(635, 100)),
}
ROOT = Path(__file__).resolve().parent / 'Sprite_sheet' / 'Gamtu'


def near_door(game):
    gate = game.stage.boss_entrance
    player = game.player
    return (player.x < gate.right and player.x + player.width > gate.left
            and player.y < gate.bottom + 45)


def update(game, dt):
    if game.life:
        game.update_life(dt)
        return
    keys = game.inputs
    if sdl2.SDLK_f in keys.pressed and near_door(game):
        game.enter_room(game.room_index + 1, hp=game.player.hp, weapon=game.player.weapon)
        return
    direction = int(sdl2.SDLK_RIGHT in keys.held) - int(sdl2.SDLK_LEFT in keys.held)
    previous_x = game.player.x
    remaining = dt
    first = True
    while remaining > 1e-9:
        step = min(PHYSICS_STEP, remaining)
        game.player.update(step, direction, first and sdl2.SDLK_c in keys.pressed,
                           game.world, dash_pressed=first and sdl2.SDLK_z in keys.pressed)
        remaining -= step
        first = False
    game.camera.follow(game.player)
    game.hero_animation.update(game.player, dt, previous_x)


def draw(game):
    visuals = game.visuals
    home = game.room_index == HOME
    if not hasattr(visuals, 'gamtu_images'):
        visuals.gamtu_images = {}
    images = visuals.gamtu_images
    if game.room_index not in images:
        images[game.room_index] = p2d.load_image(str(ROOT / ('home.png' if home else 'entrance.png')))
    camera = game.camera
    width = game.stage.width * camera.zoom
    p2d.clear_canvas()
    images[game.room_index].draw(width / 2 - camera.x * camera.zoom, WINDOW_HEIGHT / 2,
                                width, WINDOW_HEIGHT)
    if game.life:
        draw_life(visuals.life_images, game.life, camera)
    else:
        visuals.draw_dash_effect(game.player, game.hero_animation, camera)
        visuals.draw_hero(game.player, game.hero_animation, camera)
        if near_door(game):
            x, y = camera.screen_point(game.stage.boss_entrance.left + 45, 210)
            visuals.hud.text(x, y, 'F  출정길로' if home else 'F  장승마을 입장',
                             'F  Depart' if home else 'F  Enter village', centered=True)
    from pause_menu import draw as draw_pause
    draw_pause(visuals.hud, game)
    p2d.update_canvas()
