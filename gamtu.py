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
KEEPER = Resident("keeper",1080,151,60)
RESIDENTS = (SPIRIT, TRAVELER, KEEPER)
STUDY_CELLS = {  # left, bottom, width, height in the transparent atlas
    'keeper': (145,636,351,605), 'desk': (706,645,467,496),
    'cabinet': (58,33,512,512), 'lantern': (814,31,249,568),
}


def nearby_resident(game):
    if game.room_index == HOME and game.player.y < 145:
        center = game.player.x + game.player.width / 2
        return next((npc for npc in RESIDENTS if abs(center - npc.x) <= 60), None)


def draw_residents(game, images):
    for npc in RESIDENTS:
        if npc.asset == 'keeper':
            sprite = images['archive_study']
            src = STUDY_CELLS['keeper']
        else:
            if npc.asset not in images:
                images[npc.asset] = p2d.load_image(str(ROOT / (npc.asset + '.png')))
            sprite = images[npc.asset]
            src = (0,0,sprite.w,sprite.h)
        width = npc.width * game.camera.zoom
        x,y = game.camera.screen_point(npc.x,npc.center_y)
        height = width*src[3]/src[2]
        if npc is KEEPER:
            from keeper_idle import draw as draw_keeper
            draw_keeper(sprite,src,x,y-height/2,width,height,game.elapsed-game.room_started_at)
        else:
            npc_idle.draw(game,npc.asset,sprite,src,x,y-height/2,width,height)
        npc_idle.labels(game,npc.asset,x,y+height/2,
                        '대화' if npc is nearby_resident(game) else None)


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
    from archive_menu import DESK_X
    if (game.room_index == HOME and sdl2.SDLK_f in keys.pressed and game.player.y < 145
            and abs(game.player.x+game.player.width/2-DESK_X)<60):
        game.archive_open=True
        game.archive_message=""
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
        from archive_menu import DESK_X
        if 'archive_study' not in images:
            images['archive_study']=p2d.load_image(str(ROOT/'archive_study.png'))
        for key,wx,floor,h in (('cabinet',1152,105,52),('lantern',1315,102,116),('desk',DESK_X,100,76)):
            src=STUDY_CELLS[key]
            cx,cy=camera.screen_point(wx,floor+h/2)
            images['archive_study'].clip_draw(*src,cx,cy,h*src[2]/src[3]*camera.zoom,h*camera.zoom)
        x,y=camera.screen_point(DESK_X,100)
        if not game.archive_open and abs(game.player.x+game.player.width/2-DESK_X)<60 and game.player.y<145:
            visuals.hud.interact(x,y+90*camera.zoom,"비전록","Archive")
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
            hud.interact(936,55,'닫기','Close')
        elif near_door(game):
            x, y = camera.screen_point(game.stage.boss_entrance.left + 45, 210)
            visuals.hud.interact(x,y,'출정 지도' if home else '장승마을 입장',
                                 'Depart' if home else 'Enter village')
    from Ui.HUD.minimap import draw as draw_minimap
    draw_minimap(visuals.hud,game)
    if home:
        from Ui.HUD.play import currency_row
        currency_row(visuals.hud,game.rewards,'jade')
    from pause_menu import draw as draw_pause
    if game.departure_open:
        from departure_map import draw as draw_map
        draw_map(game, images)
    if game.archive_open:
        from archive_menu import draw as draw_archive
        draw_archive(game)
    draw_pause(visuals.hud, game)
    p2d.update_canvas()
