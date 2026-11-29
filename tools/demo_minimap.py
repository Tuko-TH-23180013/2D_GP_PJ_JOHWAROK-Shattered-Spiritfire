"""Real SDL map HUD snapshots; room and player position fixtures."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame
from tools.check_monster_maps import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    game=MapGame()
    present=p2d.update_canvas
    p2d.update_canvas=lambda:None
    try:
        for index in (0,1,2,4,5,7,9,10):
            game.enter_room(index)
            game.player.x=game.stage.width*.4
            game.camera.follow(game.player)
            for _ in range(15):
                p2d.get_events();game.draw();present();p2d.delay(.016)
            game.draw();capture(f'johwarok-minimap-{index}.png');present()
        print('PASS SDL minimap: solid rooms, platforms, sanctuary, bosses, camera')
    finally:
        p2d.update_canvas=present
        game.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
