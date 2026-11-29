"""Show both market crossings in the SDL game window."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p
from main import MapGame, poll_events
from tools.demo_pause import capture


def main():
    p.open_canvas(1280, 720, sync=True)
    game = MapGame()
    present = p.update_canvas
    try:
        p.update_canvas = lambda: None
        for source in (3, 10):
            game.enter_room(source)
            for enemy in game.enemies:
                enemy.hp = 0
                enemy.on_combat_hit()
            for _ in range(120):
                game.update(1/60)
            game.gear.award(game)
            assert not game.portal_open
            for chest in game.gear.chests:
                chest.opened = True
            assert game.portal_open
            for room in (source, source+1):
                gate = game.stage.boss_entrance
                game.player.x = gate.left+50
                game.player.y = gate.bottom
                game.camera.follow(game.player)
                for tick in range(125):
                    game.inputs.collect(e for e in poll_events() if e.type == sdl2.SDL_QUIT)
                    if game.inputs.quit_requested:
                        return
                    if tick == 60:
                        game.inputs.pressed.add(sdl2.SDLK_f)
                    game.update(1/60)
                    game.draw()
                    if tick in (55, 73, 119):
                        capture(f'market-gate-{room}-{tick}.png')
                    present()
                    p.delay(.014)
                assert game.room_index == room+1 and game.crossing is None
    finally:
        p.update_canvas = present
        game.release_assets()
        p.close_canvas()


if __name__ == '__main__':
    main()
