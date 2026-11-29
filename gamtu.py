"""장승마을에 들어가기 전 거점과 출정 통로."""
from pathlib import Path
from dataclasses import dataclass
import npc_idle

import sdl2
from pico2d import pico2d as p2d

from life_visual import draw as draw_life
from map_route import Room
from npc_dialogue import speak, speaker
from settings import PHYSICS_STEP, WINDOW_HEIGHT


HOME = -2
PASSAGE = -1
ROOMS = {
    HOME: Room('감투 안쪽', 'home', 1440, start_position=(155, 100),
               exit_position=(705, 100)),
    PASSAGE: Room('장승마을 출정길', 'passage', 860, exit_position=(635, 100)),
}
ROOT = Path(__file__).resolve().parent / 'Sprite_sheet' / 'Gamtu'


@dataclass(frozen=True)
class Resident:
    asset: str
    x: int
    center_y: int
    width: int


SPIRIT = Resident('spirit', 410, 270, 145)
TRAVELER = Resident('traveler', 916, 145, 102)
RESIDENTS = (SPIRIT, TRAVELER)


def nearby_resident(game):
    if game.room_index == HOME and game.player.y < 145:
        center = game.player.x + game.player.width / 2
        return next((npc for npc in RESIDENTS if abs(center - npc.x) <= 60), None)


def draw_residents(game, images):
    for npc in RESIDENTS:
        if npc.asset not in images:
            images[npc.asset] = p2d.load_image(str(ROOT / (npc.asset + '.png')))
        sprite = images[npc.asset]
        width = npc.width * game.camera.zoom
        x,y = game.camera.screen_point(npc.x,npc.center_y)
        height = width*sprite.h/sprite.w
        npc_idle.draw(game,npc.asset,sprite,(0,0,sprite.w,sprite.h),x,y-height/2,width,height)
        npc_idle.labels(game,npc.asset,x,y+height/2,
                        'F  대화' if npc is nearby_resident(game) else None)


def near_door(game):
    gate = game.stage.boss_entrance
    player = game.player
    return (player.x < gate.right and player.x + player.width > gate.left
            and player.y < gate.bottom + 45)


def update(game, dt):
    game.elapsed += dt
    if game.life:
        game.update_life(dt)
        return
    keys = game.inputs
    if game.talking_to:
        if sdl2.SDLK_f in keys.pressed:
            game.talking_to = None
        return
    if sdl2.SDLK_f in keys.pressed and nearby_resident(game):
        game.talking_to = nearby_resident(game)
        game.resident_line = speak(game.talking_to.asset, game.resident_turns)
        return
    if sdl2.SDLK_f in keys.pressed and near_door(game):
        if game.room_index == HOME:
            game.departure_open = True
        else:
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
    if home:
        draw_residents(game, images)
    if game.life:
        draw_life(visuals.life_images, game.life, camera)
    else:
        visuals.draw_dash_effect(game.player, game.hero_animation, camera)
        visuals.draw_hero(game.player, game.hero_animation, camera)
        if game.talking_to:
            from equipment_ui import frame
            frame((245, 32, 1035, 150))
            hud = visuals.hud
            hud.text(275, 124, speaker(game.talking_to.asset))
            hud.text(275, 83, game.resident_line)
            hud.text(916, 55, 'F  닫기', 'F  Close')
        elif near_door(game):
            x, y = camera.screen_point(game.stage.boss_entrance.left + 45, 210)
            visuals.hud.text(x, y, 'F  출정 지도' if home else 'F  장승마을 입장',
                             'F  Depart' if home else 'F  Enter village', centered=True)
    if home:
        from currency_visuals import draw_icon
        from Ui.HUD.play import frame, GOLD
        frame((1060,653,1262,700))
        draw_icon('jade',1086,677,25)
        visuals.hud.text(1107,677,'옥석','Jade',font=visuals.hud.small,color=GOLD)
        visuals.hud.text(1202,677,str(game.rewards.jade),centered=True)
    from pause_menu import draw as draw_pause
    if game.departure_open:
        from departure_map import draw as draw_map
        draw_map(game, images)
    draw_pause(visuals.hud, game)
    p2d.update_canvas()
