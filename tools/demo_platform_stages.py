"""스테이지별 실제 물리 자동 경로 시연. 적 처치만 fixture, 이동은 키 입력."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame
from tools.platform_route import controls,arrived
from tools.check_monster_maps import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    game = MapGame()
    present = p2d.update_canvas
    try:
        p2d.update_canvas = lambda: None
        for index in ((1,7,8,9) if '--expanded' in sys.argv else (2,) if '--pottery' in sys.argv else (3,9) if '--route-v2' in sys.argv else (0,) if '--first' in sys.argv else (0,1,2,3,6,7,8,9)):
            game.enter_room(index)
            if '--giant' in sys.argv:
                game.player.abilities.giant_remaining=1000
                game.player.refresh_stats()
            game.draw()
            capture(f'johwarok-platform-{index}-entry.png')
            present()
            if '--views' in sys.argv:
                # 카메라/HUD 보정 확인 전용. 이동 완주 시연과 별개의 상태 주입 장면.
                game.player.x,game.player.y = game.stage.route[-1]
                game.camera.follow(game.player)
                game.draw()
                capture(f'johwarok-platform-{index}-camera-final.png')
                present()
                p2d.get_events()
                p2d.delay(1)
                continue
            route = game.stage.route[1:]
            for waypoint,target in enumerate(route):
                for tick in range(60*8):
                    if any(e.type == sdl2.SDL_QUIT for e in p2d.get_events()): return
                    # 전투 난도 검증이 아닌 경로 시연: 전투 구역 적은 처치 상태 주입.
                    for enemy in game.enemies:
                        if enemy.hp > 0:
                            enemy.hp = 0
                            enemy.on_combat_hit()
                    game.inputs.collect([])
                    d,j = controls(game.player,target)
                    game.inputs.held = {sdl2.SDLK_RIGHT} if d>0 else {sdl2.SDLK_LEFT} if d<0 else set()
                    game.inputs.pressed = {sdl2.SDLK_c} if j else set()
                    if game.player.grounded and game.player.y > target[1]+5 and abs(game.player.x-target[0]) < 40:
                        game.inputs.held.add(sdl2.SDLK_DOWN)
                        game.inputs.pressed.add(sdl2.SDLK_c)
                    game.update(1/60)
                    game.draw()
                    present()
                    # 약 2배속 시연. 물리는 항상 60fps.
                    p2d.delay(.008)
                    if arrived(game.player,target): break
                else: raise AssertionError((index,target,game.player.x,game.player.y))
                if waypoint in ((0,3,6,9,len(route)-1) if '--pottery' in sys.argv else (3,len(route)-1)):
                    game.draw()
                    capture(f'johwarok-platform-{index}-waypoint-{waypoint}.png')
                    present()
            assert game.room_clear
            # Reward fixture; physical movement remains driven by inputs.
            for chest in game.gear.chests:
                game.gear.chest_open=chest
                chest.selected=0
                chest.claim(game)
                if chest.delivered_drop and not chest.received:
                    game.gear.open=True
                    game.gear.pending=chest.delivered_drop
                    game.gear.replace(0,game.player)
                    game.gear.open=False
            game.gear.drops=[d for d in game.gear.drops if d.consumed]
            game.inputs.held.clear()
            game.inputs.pressed = {sdl2.SDLK_f}
            game.update(.016)
            assert game.room_index == index+1
            print('PASS: actual platform route and F portal',index,flush=True)
    finally:
        p2d.update_canvas = present
        game.release_assets()
        p2d.close_canvas()


if __name__ == '__main__': main()
