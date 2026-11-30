"""Open the final arena for keyboard play without using the player's save."""
import sys
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sdl2
from play_mode import MapGame, MAX_DT, WINDOW_HEIGHT, WINDOW_WIDTH, p2d, poll_events


def main():
    p2d.open_canvas(WINDOW_WIDTH, WINDOW_HEIGHT, sync=True)
    game = MapGame()
    try:
        game.enter_room(12)
        boss = game.boss
        boss.hp = boss.max_hp // 2
        boss.on_combat_hit()
        boss.pattern_index = 2
        game.player.x = boss.x + boss.width / 2 - 65
        game.camera.follow(game.player)
        sdl2.SDL_SetWindowTitle(p2d.window, "신수목 2페이즈 | 방향키로 시작".encode())
        sdl2.SDL_RaiseWindow(p2d.window)
        started = False
        previous = perf_counter()
        while True:
            now = perf_counter()
            game.inputs.collect(poll_events())
            if game.inputs.quit_requested:
                break
            if not started and game.inputs.pressed:
                started = True
                sdl2.SDL_SetWindowTitle(p2d.window, "신수목 2페이즈".encode())
            if started:
                game.update(min(MAX_DT, now - previous))
            previous = now
            game.draw()
            p2d.delay(.008)
    finally:
        game.release_assets()
        p2d.close_canvas()


if __name__ == "__main__":
    main()
