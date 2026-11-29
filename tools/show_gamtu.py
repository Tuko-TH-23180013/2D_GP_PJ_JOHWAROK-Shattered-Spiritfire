"""Walk the hub and both doors in an SDL window using injected movement inputs."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p
from gamtu import HOME, PASSAGE, RESIDENTS, near_door, nearby_resident
from main import MapGame, poll_events
from tools.demo_pause import capture


def main():
    p.open_canvas(1280, 720, sync=True)
    game = MapGame(start_at_home=True)
    present = p.update_canvas
    p.update_canvas = lambda: None
    visited_wing = False
    spoken = set()
    close_at = 0
    try:
        for frame in range(1500):
            game.inputs.collect(poll_events())
            if game.inputs.quit_requested:
                return
            if game.room_index == HOME and game.player.x > 1350:
                visited_wing = True
            if game.room_index < 0 and not game.life:
                returning = game.room_index == HOME and visited_wing
                game.inputs.held = {sdl2.SDLK_LEFT if returning else sdl2.SDLK_RIGHT}
                npc = nearby_resident(game)
                if game.talking_to:
                    if frame == close_at:
                        game.inputs.pressed.add(sdl2.SDLK_f)
                elif npc and npc not in spoken:
                    game.inputs.pressed.add(sdl2.SDLK_f)
                    close_at = frame + 65
                elif (returning or game.room_index == PASSAGE) and near_door(game):
                    game.inputs.pressed.add(sdl2.SDLK_f)
            previous = game.room_index
            if game.departure_open:
                game.inputs.clicks = [(640, 360)]
            game.update(1 / 60)
            game.draw()
            if game.departure_open:
                capture('gamtu-departure-map.png')
                present()
                p.delay(1)
            if game.talking_to and game.talking_to not in spoken:
                spoken.add(game.talking_to)
                capture(f'gamtu-talk-{game.talking_to.asset}.png')
            if frame == 55 or previous != game.room_index:
                capture(f'gamtu-room-{game.room_index}.png')
            present()
            p.delay(.012)
            if game.room_index == 0:
                assert visited_wing and game.enemies and game.saved_room is None
                assert spoken == set(RESIDENTS)
                p.delay(1)
                print('PASS revival, right wing, central door, passage, first encounter')
                return
        raise AssertionError('Village not reached')
    finally:
        p.update_canvas = present
        game.release_assets()
        p.close_canvas()


if __name__ == '__main__':
    main()
